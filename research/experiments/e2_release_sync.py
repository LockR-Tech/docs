"""E2 (challenge C2): does the drone release the parcel only after the lid is fully open?

Real product code: cabinet LockerService + LidController, drone DeliveryTracker + ServoReleaser + MqttPublisher
(signed MQTT 5 messages). The backend (Java, DroneLockerCommunicationService) is replaced by `Relay`, which follows
its contract: LID_OPENED with the release order is sent only for a SUCCESS result with a hardware confirmation.

    python e2_release_sync.py [runs]
"""
import json
import random
import sys
import threading
import time
import uuid

from cabinet_rig import BOX, LOCKER, Backend, Cabinet, configure
from common import IOT, percentile, wait_for, write_csv, write_manifest
from mini_broker import MiniBroker

sys.path.insert(0, str(IOT / "drone-iot"))

from lockr_drone.config import Settings                                 # noqa: E402
from lockr_drone.delivery import DeliveryTracker                        # noqa: E402
from lockr_drone.mqtt_publisher import MqttPublisher                    # noqa: E402
from lockr_drone.release import ServoReleaser                           # noqa: E402
from lockr_drone.signing import SIGNATURE_PROPERTY, sign                # noqa: E402

import paho.mqtt.client as paho                                         # noqa: E402
from paho.mqtt.packettypes import PacketTypes                           # noqa: E402
from paho.mqtt.properties import Properties                             # noqa: E402

PORT = 18832
RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
DRONE, KEY, MARKER, ORDER = "LAB-DRONE", "lab-key-not-a-secret", 1, 900
EVENTS, COMMANDS = "lockr/drone/delivery/events", "lockr/drone/delivery/commands"
NORMAL_SPS, SLOW_SPS = 800, 160                  # 400 steps: 0.5 s and 2.5 s of travel
LOOP_S = 1.0                                     # PUBLISH_INTERVAL_S of the drone bridge (product default)
CONFIRMED = ("LIMIT_SWITCH", "STEP_COUNT")


class Relay:
    """Backend stand-in: routes cabinet results to the drone according to the product's contract."""

    def __init__(self, *, lose_first_success=False, delay_s=0.0, copies=1, forge=False, retry_s=1.5):
        self.lose_first_success, self.delay_s, self.copies = lose_first_success, delay_s, copies
        self.forge, self.retry_s = forge, retry_s
        self.command_id = None
        self.sent_at = self.confirmed_at = None
        self.final = threading.Event()
        self.opens_sent = 0
        self.cabinet = Backend(PORT)
        self.cabinet.on_result = self._cabinet_result
        self.client = paho.Client(paho.CallbackAPIVersion.VERSION2, protocol=paho.MQTTv5,
                                  client_id=f"relay-{uuid.uuid4().hex[:8]}")
        self.client.on_message = self._drone_event
        self.client.connect("127.0.0.1", PORT)
        self.client.loop_start()
        self.client.subscribe(EVENTS, qos=1)

    def command(self, event, key=KEY, signed=True, **extra):
        body = json.dumps({"messageId": str(uuid.uuid4()), "eventType": event, "droneId": DRONE,
                           "orderId": ORDER, **extra})
        props = None
        if signed:
            props = Properties(PacketTypes.PUBLISH)
            props.UserProperty = (SIGNATURE_PROPERTY, sign(key, COMMANDS, body))
        self.client.publish(COMMANDS, body, qos=1, properties=props)

    def target(self):
        self.command("DELIVERY_TARGET", missionId=1, lockerId=LOCKER, compartmentId=BOX, arucoMarkerId=MARKER,
                     arucoDictionary="DICT_4X4_50", mode="REAL_OUTDOOR")

    def _drone_event(self, client, userdata, msg):
        data = json.loads(msg.payload)
        if data["eventType"] != "MARKER_DETECTED" or self.command_id:
            return
        self.command_id = f"open-{uuid.uuid4().hex}"
        self.command("MARKER_VALIDATED")
        self._open()
        threading.Thread(target=self._retry, daemon=True).start()
        if self.forge:                                        # while the lid is still moving
            self.command("LID_OPENED", signed=False, parcelRelease=True, lidConfirmation="STEP_COUNT")
            self.command("LID_OPENED", key="another-key", parcelRelease=True, lidConfirmation="STEP_COUNT")

    def _open(self):
        self.opens_sent += 1
        at = self.cabinet.send("open", self.command_id, expires_in_s=120)
        self.sent_at = self.sent_at or at

    def _retry(self):
        for _ in range(5):
            if self.final.wait(self.retry_s + (2.6 if self.opens_sent == 1 else 0)):
                return
            self._open()                                      # same command ID, as the backend does

    def _cabinet_result(self, p):
        if p["commandId"] != self.command_id:
            return
        if p["status"] == "ACCEPTED":
            self.command("LID_OPENING")
            return
        if p["status"] == "SUCCESS" and p.get("lidConfirmation") in CONFIRMED and p["hwState"] == "OPEN":
            if self.lose_first_success:
                self.lose_first_success = False               # the result message is lost on the way
                return
            if self.final.is_set():
                return
            self.final.set()
            self.confirmed_at = time.perf_counter()

            def forward():
                time.sleep(self.delay_s)
                for _ in range(self.copies):
                    self.command("LID_OPENED", parcelRelease=True, lidConfirmation=p["lidConfirmation"],
                                 sessionId="lab")
            threading.Thread(target=forward, daemon=True).start()
        else:
            self.final.set()
            self.command("LID_OPEN_FAILED", errorCode=p.get("errorCode"), errorMessage="lid did not open")

    def close(self):
        self.final.set()
        self.client.loop_stop()
        self.client.disconnect()
        self.cabinet.close()


class Drone:
    """The main loop of drone-iot/main.py (tracker, publisher, releaser) with a recording servo."""

    def __init__(self):
        settings = Settings(drone_id=DRONE, mavlink_port="", mavlink_baud=0, message_rate_hz=2, publish_interval_s=LOOP_S,
                            heartbeat_timeout_s=5, stale_after_s=5, mqtt_host="127.0.0.1", mqtt_port=PORT,
                            mqtt_tls=False, device_key=KEY)
        self.servo = []                                       # (time, angle)
        self.tracker = DeliveryTracker(DRONE, stable_frames=5, stable_seconds=0.2, servo_enabled=True,
                                       response_timeout_s=15, lid_timeout_s=180)
        self.releaser = ServoReleaser(lambda a: self.servo.append((time.perf_counter(), a)), hold_s=0.2)
        self.publisher = MqttPublisher(settings)
        self.publisher.publish_discovery = lambda: None       # no host address in the lab messages
        self.publisher.delivery_command_listener = self.tracker.handle_command
        self.publisher.start()
        if not wait_for(lambda: self.publisher.connected, 10):
            raise RuntimeError("drone did not connect")
        time.sleep(0.15)
        self.stop = threading.Event()
        self.threads = [threading.Thread(target=self._loop, daemon=True), threading.Thread(target=self._camera, daemon=True)]
        [t.start() for t in self.threads]

    def _camera(self):
        while not self.stop.wait(0.04):
            event = self.tracker.observe([(MARKER, (0.0, 0.0, 1.2))])
            if event:
                self.publisher.publish_delivery_event(event)

    def _release(self):
        r = self.releaser.release()
        self.tracker.release_finished(r.ok, r.attempts, r.error, r.warning, {})

    def _loop(self):
        self.stop.wait(random.random() * LOOP_S)              # random phase of the 1 s loop
        while not self.stop.wait(LOOP_S):
            self.tracker.tick()
            if self.tracker.claim_release():
                threading.Thread(target=self._release, daemon=True).start()

    def close(self):
        self.stop.set()
        [t.join(2) for t in self.threads]
        self.publisher.stop()


def run_once(sps=NORMAL_SPS, fail_midway=False, **relay_options):
    cab = Cabinet("FULL", position_steps=0, steps_per_sec=sps)
    relay, drone = Relay(**relay_options), Drone()
    relay.target()
    if fail_midway:
        def jam():
            if wait_for(lambda: cab.lid.progress > 150, 10):
                cab.lid.stop()
        threading.Thread(target=jam, daemon=True).start()
    relay.final.wait(20)
    wait_for(lambda: len(drone.servo) >= 2, 4.5 + relay.delay_s if not fail_midway else 3.0)
    time.sleep(0.3)
    opened = [t for t, a in drone.servo if a == 180.0]
    moves = cab.lid.activations
    full_open = moves[-1][1] if moves and cab.lid.state.value == "OPEN" else None
    out = dict(
        releases=len(opened), motor_activations=len(moves), open_commands=relay.opens_sent,
        lid_travel_s=round(moves[0][1] - moves[0][0], 3) if moves else "",
        command_to_full_open_s=round(full_open - relay.sent_at, 3) if full_open and relay.sent_at else "",
        full_open_to_servo_s=round(opened[0] - full_open, 3) if opened and full_open else "",
        confirm_to_servo_s=round(opened[0] - relay.confirmed_at, 3) if opened and relay.confirmed_at else "",
        premature=sum(1 for t in opened if full_open is None or t < full_open),
        # Counter-factual baseline on the same run: release a fixed time after the command, without confirmation.
        timer_premature=int(full_open is None or (relay.sent_at + TIMER_S) < full_open),
    )
    drone.close()
    relay.close()
    cab.close()
    return out


TIMER_S = 1.2 * 400 / NORMAL_SPS                              # nominal travel + 20 %

SCENARIOS = {                                                 # (arguments, releases expected)
    "S1 normal opening": ({}, 1),
    "S2 slow lid (5 times slower)": ({"sps": SLOW_SPS}, 1),
    "S3 lid stops midway": ({"fail_midway": True}, 0),
    "S4 result message lost, command resent": ({"lose_first_success": True}, 1),
    "S5 backend update delayed 2 s": ({"delay_s": 2.0}, 1),
    "S6 release order delivered 5 times": ({"copies": 5}, 1),
    "S7 forged release order while opening": ({"forge": True, "sps": SLOW_SPS}, 1),
}


def main():
    started, rows = time.time(), []
    configure(PORT)
    broker = MiniBroker(port=PORT).start()
    for name, (options, expected) in SCENARIOS.items():
        for run in range(RUNS):
            r = run_once(**options)
            r["correct"] = int(r["releases"] == expected and r["premature"] == 0)
            rows.append({"scenario": name, "run": run + 1, "expected_releases": expected, **r})
        part = [x for x in rows if x["scenario"] == name]
        gap = [x["full_open_to_servo_s"] for x in part if x["full_open_to_servo_s"] != ""]
        print(f"{name:40s} releases {sum(x['releases'] for x in part):3d}/{expected * RUNS:3d} "
              f"premature {sum(x['premature'] for x in part)} timer-premature {sum(x['timer_premature'] for x in part)} "
              f"correct {sum(x['correct'] for x in part)}/{len(part)} "
              f"full-open->servo min {min(gap, default=0):.2f} p50 {percentile(gap, 50):.2f} max {max(gap, default=0):.2f} s",
              flush=True)
    write_csv("e2_runs.csv", rows)
    write_manifest("e2", started, runs_per_scenario=RUNS, drone_loop_s=LOOP_S, timer_baseline_s=TIMER_S,
                   lid="400 steps on simulated GPIO, 800 or 160 steps/s", broker="mini_broker.py (loopback)")
    broker.stop()


if __name__ == "__main__":
    main()
