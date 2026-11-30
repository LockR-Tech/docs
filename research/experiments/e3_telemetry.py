"""E3 (challenge C3): MAVLink-to-MQTT telemetry bridge.

The product bridge (iot/drone-iot/main.py) runs unchanged as a child process. A synthetic autopilot sends MAVLink 2
messages over UDP; a subscriber on the same machine (one clock) measures delivery, latency and recovery.

    python e3_telemetry.py [scale]        scale 1.0 = full durations
"""
import asyncio
import json
import os
import random
import subprocess
import sys
import threading
import time
from pathlib import Path

os.environ["MAVLINK20"] = "1"

from pymavlink import mavutil                                           # noqa: E402

import paho.mqtt.client as paho                                         # noqa: E402

from common import IOT, percentile, wait_for, write_csv, write_manifest  # noqa: E402
from mini_broker import MiniBroker                                      # noqa: E402

SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
HOST = "127.0.0.2"                       # the bridge refuses "localhost"/127.0.0.1 by design; still loopback only
BROKER_PORT, PROXY_PORT, MAV_PORT = 18833, 18834, 14655
DRONE = "LAB-DRONE"
RNG = random.Random(20261130)


class Autopilot(threading.Thread):
    """Heartbeat at 1 Hz; position, GPS, battery, speed and landed state at 2 Hz (MESSAGE_RATE_HZ default)."""

    def __init__(self):
        super().__init__(daemon=True)
        self.alive = threading.Event()
        self.alive.set()
        self.done = threading.Event()

    def run(self):
        link = mavutil.mavlink_connection(f"udpout:127.0.0.1:{MAV_PORT}", source_system=1, source_component=1)
        m, start, i = mavutil.mavlink, time.time(), 0
        while not self.done.wait(0.5):
            if not self.alive.is_set():
                continue
            ms = int((time.time() - start) * 1000) & 0xFFFFFFFF
            try:
                if i % 2 == 0:
                    link.mav.heartbeat_send(m.MAV_TYPE_HEXAROTOR, m.MAV_AUTOPILOT_ARDUPILOTMEGA,
                                            m.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, 4, m.MAV_STATE_ACTIVE)
                link.mav.global_position_int_send(ms, 100000000 + i, 1060000000, 30000, 20000, 500, 0, 0, 9000)
                link.mav.gps_raw_int_send(ms * 1000, 3, 100000000 + i, 1060000000, 30000, 80, 80, 500, 0, 14)
                link.mav.sys_status_send(0, 0, 0, 100, 15200, 900, 76, 0, 0, 0, 0, 0, 0)
                link.mav.vfr_hud_send(5.0, 5.0, 90, 40, 20.0, 0.0)
                link.mav.extended_sys_state_send(0, m.MAV_LANDED_STATE_IN_AIR)
            except OSError:
                pass                                          # nobody is listening yet
            i += 1


class Proxy:
    """TCP relay between the bridge and the broker: adds delay and jitter, and cuts the connection on demand."""

    def __init__(self):
        self.delay = (0.0, 0.0)
        self.conns: set = set()
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()
        asyncio.run_coroutine_threadsafe(asyncio.start_server(self._serve, HOST, PROXY_PORT), self.loop).result(5)

    async def _pipe(self, reader, writer):
        try:
            while data := await reader.read(4096):
                low, high = self.delay
                if high:
                    await asyncio.sleep(RNG.uniform(low, high))
                writer.write(data)
                await writer.drain()
        except (ConnectionError, OSError):
            pass
        finally:
            writer.close()

    async def _serve(self, reader, writer):
        try:
            up_r, up_w = await asyncio.open_connection("127.0.0.1", BROKER_PORT)
        except OSError:
            writer.close()
            return
        pair = (writer, up_w)
        self.conns.add(pair)
        await asyncio.gather(self._pipe(reader, up_w), self._pipe(up_r, writer))
        self.conns.discard(pair)

    def cut(self):
        def go():
            for a, b in list(self.conns):
                a.transport.abort()
                b.transport.abort()
        self.loop.call_soon_threadsafe(go)


class Subscriber:
    def __init__(self):
        self.rows = []                                        # (arrival epoch, payload)
        self.client = None
        self.connect()

    def connect(self):
        self.client = paho.Client(paho.CallbackAPIVersion.VERSION2, protocol=paho.MQTTv5, client_id="lab-subscriber")
        self.client.reconnect_delay_set(1, 1)
        self.client.on_message = lambda c, u, msg: self.rows.append((time.time(), json.loads(msg.payload)))
        self.client.on_connect = lambda c, *a: c.subscribe(f"lockr/drones/{DRONE}/telemetry", qos=0)
        self.client.connect("127.0.0.1", BROKER_PORT)
        self.client.loop_start()

    def since(self, t0):
        return [(t, p) for t, p in list(self.rows) if t >= t0]


def start_bridge(port=BROKER_PORT, host=HOST):
    env = {**os.environ, "DRONE_ID": DRONE, "MAVLINK_PORT": f"udpin:127.0.0.1:{MAV_PORT}", "MQTT_HOST": host,
           "MQTT_PORT": str(port), "MQTT_TLS": "false", "DEVICE_KEY": "lab-key-not-a-secret", "MQTT_USERNAME": "",
           "MQTT_PASSWORD": "", "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.Popen([sys.executable, "main.py", "--no-camera"], cwd=IOT / "drone-iot", env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def observed_epoch(p):
    """Time stamp written by the bridge when it built the message."""
    from datetime import datetime
    at = p["observedAt"]
    return at / 1000 if isinstance(at, (int, float)) else datetime.fromisoformat(str(at).replace("Z", "+00:00")).timestamp()


def window(sub, t0, t1):
    part = [(t, p) for t, p in sub.since(t0) if t <= t1]
    seq = [p["sequence"] for _, p in part]
    produced = max(seq) - min(seq) + 1 if seq else 0
    lat = [(t - observed_epoch(p)) * 1000 for t, p in part]
    gaps = [b[0] - a[0] for a, b in zip(part, part[1:])]
    return dict(produced=produced, received=len(set(seq)), duplicates=len(seq) - len(set(seq)),
                delivery_ratio=round(len(set(seq)) / produced, 4) if produced else 0,
                lat_mean_ms=round(sum(lat) / len(lat), 2) if lat else "", lat_p95_ms=round(percentile(lat, 95), 2) if lat else "",
                lat_max_ms=round(max(lat), 2) if lat else "",
                interval_mean_s=round(sum(gaps) / len(gaps), 3) if gaps else "",
                interval_p95_s=round(percentile(gaps, 95), 3) if gaps else "", interval_max_s=round(max(gaps), 3) if gaps else "")


def stop(proc):
    proc.terminate()
    proc.wait(10)


def main():
    started, summary, recoveries, raw = time.time(), [], [], []
    broker = MiniBroker("127.0.0.1", BROKER_PORT)
    broker.start()
    proxy, sub, pilot = Proxy(), Subscriber(), Autopilot()
    pilot.start()

    # N1 normal operation (through the proxy with no delay, so every scenario uses the same path)
    t0 = time.time()
    bridge = start_bridge(PROXY_PORT)
    if not wait_for(lambda: sub.since(t0), 30):
        raise RuntimeError("bridge produced no telemetry")
    time.sleep(8)
    t0 = time.time()
    time.sleep(300 * SCALE)
    summary.append({"scenario": "N1 normal", **window(sub, t0, time.time())})
    raw += [("N1", t, p["sequence"], (t - observed_epoch(p)) * 1000) for t, p in sub.since(t0)]

    # N2 unstable network: 50-300 ms added per packet and direction, connection cut every 20-40 s
    t0 = time.time()
    proxy.delay = (0.05, 0.30)
    end = t0 + 300 * SCALE
    while time.time() < end:
        time.sleep(min(RNG.uniform(20, 40), max(0.1, end - time.time())))
        if time.time() < end - 5:
            at = time.time()
            proxy.cut()
            ok = wait_for(lambda: any(t > at + 0.5 for t, _ in sub.since(at)), 60, 0.02)
            first = min((t for t, _ in sub.since(at + 0.5)), default=None)
            recoveries.append({"scenario": "N2 connection cut", "event": len(recoveries) + 1, "outage_s": 0,
                               "recovery_s": round(first - at, 2) if ok and first else ""})
    summary.append({"scenario": "N2 unstable network", **window(sub, t0, time.time())})
    raw += [("N2", t, p["sequence"], (t - observed_epoch(p)) * 1000) for t, p in sub.since(t0)]
    proxy.delay = (0.0, 0.0)
    time.sleep(6)

    # N3 broker outage of 10 s, ten times; recovery = broker back -> first telemetry received
    t0 = time.time()
    for k in range(max(2, round(10 * SCALE))):
        broker.stop()
        proxy.cut()
        time.sleep(10)
        broker.start()
        up = time.time()
        ok = wait_for(lambda: sub.since(up), 90, 0.02)
        first = min((t for t, _ in sub.since(up)), default=None)
        recoveries.append({"scenario": "N3 broker outage 10 s", "event": k + 1, "outage_s": 10,
                           "recovery_s": round(first - up, 2) if ok and first else ""})
        time.sleep(5)
    summary.append({"scenario": "N3 broker outages", **window(sub, t0, time.time())})

    # N4 autopilot silent for 10 s, five times: the bridge must report the loss instead of repeating old values
    for k in range(max(2, round(5 * SCALE))):
        pilot.alive.clear()
        off = time.time()
        found = wait_for(lambda: any(p["link"]["mavlink"] != "connected" for _, p in sub.since(off)), 30, 0.05) \
            if "link" in sub.rows[-1][1] else False
        at = next((t for t, p in sub.since(off) if p["link"]["mavlink"] != "connected"), None) if found else None
        time.sleep(max(0, 10 - (time.time() - off)))
        pilot.alive.set()
        on = time.time()
        back = wait_for(lambda: any(p["link"]["mavlink"] == "connected" for _, p in sub.since(on)), 30, 0.05)
        bt = next((t for t, p in sub.since(on) if p["link"]["mavlink"] == "connected"), None) if back else None
        recoveries.append({"scenario": "N4 autopilot loss: detection", "event": k + 1, "outage_s": 10,
                           "recovery_s": round(at - off, 2) if at else ""})
        recoveries.append({"scenario": "N4 autopilot loss: recovery", "event": k + 1, "outage_s": 10,
                           "recovery_s": round(bt - on, 2) if bt else ""})
        time.sleep(6)
    stop(bridge)

    # N5 bridge process restarted ten times (Raspberry Pi reconnection): start -> first telemetry
    for k in range(max(2, round(10 * SCALE))):
        at = time.time()
        bridge = start_bridge(PROXY_PORT)
        ok = wait_for(lambda: sub.since(at), 60, 0.02)
        first = min((t for t, _ in sub.since(at)), default=None)
        recoveries.append({"scenario": "N5 bridge restart", "event": k + 1, "outage_s": "",
                           "recovery_s": round(first - at, 2) if ok and first else ""})
        time.sleep(2)
        stop(bridge)
        time.sleep(1)

    pilot.done.set()
    for s in summary:
        print(s)
    for name in dict.fromkeys(r["scenario"] for r in recoveries):
        v = [r["recovery_s"] for r in recoveries if r["scenario"] == name and r["recovery_s"] != ""]
        n = sum(r["scenario"] == name for r in recoveries)
        print(f"{name:32s} n {n} recovered {len(v)} min {min(v):.2f} p50 {percentile(v, 50):.2f} max {max(v):.2f} s")
    write_csv("e3_summary.csv", summary)
    write_csv("e3_recovery.csv", recoveries)
    write_csv("e3_messages.csv", [{"scenario": s, "arrival_epoch": round(t, 3), "sequence": q, "latency_ms": round(l, 3)}
                                  for s, t, q, l in raw])
    write_manifest("e3", started, scale=SCALE, bridge="iot/drone-iot/main.py --no-camera (child process)",
                   broker="mini_broker.py (loopback) behind a TCP proxy", publish_interval_s=1)


if __name__ == "__main__":
    main()
