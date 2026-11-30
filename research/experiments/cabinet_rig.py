"""Cabinet test rig: the product's own controller code (iot repo) on simulated GPIO, plus a backend-side MQTT client.

Nothing here drives hardware: FakePins records every step pulse and relay pulse the controller would emit.
"""
from __future__ import annotations

import inspect
import json
import logging
import sys
import tempfile
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone

from common import IOT, wait_for

sys.path.insert(0, str(IOT))

from config.settings import settings                                   # noqa: E402
from hardware.gpio_locker import GpioLockerManager                     # noqa: E402
from hardware.gpio_pins import FakePins                                # noqa: E402
from hardware.lid_controller import LidController                      # noqa: E402
from infracstructure.cabinet_state import CabinetState                 # noqa: E402
from infracstructure.mqtt_client import MQTTClientWrapper              # noqa: E402
from services.locker_service import LockerService                      # noqa: E402

# iot after the fix of 30/11/2026 keeps executed command IDs in a file (command_journal_file); before it, FIXED
# installs the laboratory version of the same idea (candidate_fix.py).
JOURNAL = "command_journal_file" in inspect.signature(LockerService.__init__).parameters

import paho.mqtt.client as paho                                        # noqa: E402

logging.disable(logging.CRITICAL)

LOCKER, BOX, SLOT = 7, 41, 1
PUL, DIR, HOME, END = 18, 27, 17, 10
RELAYS, DOORS = [17, 27, 22, 23, 24, 25, 16], [5, 6, 12, 13, 19, 26, 20]
FULL_STEPS = 400                         # scaled rail; CAB-TU01 has 36 revolutions x 200 steps


def configure(port: int) -> None:
    settings.MQTT_BROKER, settings.MQTT_PORT, settings.MQTT_USE_TLS = "127.0.0.1", port, False
    settings.MQTT_USERNAME = settings.MQTT_PASSWORD = ""
    settings.MQTT_TRANSPORT = "tcp"
    settings.REQUIRE_DOOR_SENSOR = False
    settings.LID_REQUIRE_LIMIT_SWITCH = False           # as on CAB-TU01: no limit switch wired
    settings.LID_BYPASS_PHYSICAL_MOTION = False


class CountingLid(LidController):
    """LidController + a record of every movement that emitted at least one step pulse."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.activations = []            # (start, end, pulses, direction)
        self.hide_position = False

    def _move(self, toward_end, motion, step_budget=None, reach_on_budget=False):
        started = time.perf_counter()
        result = super()._move(toward_end, motion, step_budget, reach_on_budget)
        if result.get("steps"):
            self.activations.append((started, time.perf_counter(), result["steps"], "open" if toward_end else "close"))
        return result

    def status(self):
        s = super().status()
        if self.hide_position:
            s["state"] = "UNKNOWN"
        return s


class Cabinet:
    """variant: FULL (product) | FIXED (product after the fix; before it, product + candidate_fix.py) | NO_ID |
    NO_POSITION | NO_EXPIRY | NONE (no guard at all)."""

    def __init__(self, variant: str = "FULL", position_steps: int | None = 0, steps_per_sec: int = 4000):
        self.variant = variant
        self.tmp = tempfile.TemporaryDirectory()
        self.lid_pins, self.door_pins = FakePins(), FakePins()
        keeps_position = variant not in ("NO_POSITION", "NONE")
        self.lid = CountingLid(self.lid_pins, pul_pin=PUL, dir_pin=DIR, home_pin=HOME, end_pin=END,
                               steps_per_sec=steps_per_sec, start_steps_per_sec=steps_per_sec, ramp_steps=0,
                               max_steps=FULL_STEPS, pulse_us=0, steps_per_rev=100,
                               position_travel=keeps_position, step_active_low=False).start()
        self.lid.hide_position = not keeps_position
        if keeps_position and position_steps is not None:
            self.lid.set_position(position_steps / 100)
        self.doors = GpioLockerManager(self.door_pins, RELAYS, DOORS, unlock_ms=5, settle_ms=5, close_wait_ms=1,
                                       poll_ms=10_000, debounce_ms=50).start()
        self.state = CabinetState(state_path=f"{self.tmp.name}/s.json", fallback_locker_id=str(LOCKER))
        self._start_service()

    def _start_service(self):
        self.mqtt = MQTTClientWrapper()
        journal = {"command_journal_file": f"{self.tmp.name}/journal.json"} if JOURNAL else {}
        self.service = LockerService(self.mqtt, None, serial_manager=self.doors, cabinet_state=self.state,
                                     lids={1: self.lid}, **journal)
        if self.variant in ("NO_ID", "NONE"):
            self.service._drone_lid_cached = lambda key: None
            self.service._drone_lid_done = lambda key, payload: None
            if JOURNAL:
                self.service._journal.claim = lambda key: None
                self.service._journal.done = lambda key, payload: None
        if self.variant in ("NO_EXPIRY", "NONE"):
            self.service._expired = lambda expires_at: False
        if self.variant == "FIXED" and not JOURNAL:
            import candidate_fix
            candidate_fix.install(self.service, self.lid, f"{self.tmp.name}/commands.json")
        self.mqtt.callback = self.service.handle_incoming_message
        self.mqtt.start()
        self.service.refresh_subscriptions()
        if not wait_for(lambda: self.mqtt.is_connected, 10):
            raise RuntimeError("cabinet did not connect")
        time.sleep(0.15)                 # SUBACK

    def restart(self, keep_position: bool = True):
        """Controller process restart: the command memory (RAM) is lost; the lid position is kept in a file by the
        product, so keep_position=False models a power cut while moving or a moved lid (position unknown)."""
        self.service.shutdown()
        self.mqtt.stop()
        if not keep_position:
            self.lid.set_position(None)
        self._start_service()

    def relay_pulses(self) -> int:
        return sum(1 for _, high in self.door_pins.history if high)

    def close(self):
        self.service.shutdown()
        self.mqtt.stop()
        self.doors.close()
        self.lid.shutdown()
        self.tmp.cleanup()


class Backend:
    """The backend end of the MQTT contract: publishes commands at QoS 1 and records every result with its time."""

    def __init__(self, port: int):
        self.results = []                # (perf_counter, action, payload)
        self.on_result = None
        self.client = paho.Client(paho.CallbackAPIVersion.VERSION2, client_id=f"backend-{uuid.uuid4().hex[:8]}")
        self.client.on_message = self._message
        self._ready = threading.Event()
        self.client.on_subscribe = lambda *a: self._ready.set()
        self.client.connect("127.0.0.1", port)
        self.client.loop_start()
        self.client.subscribe(f"cabinet/{LOCKER}/command/+/result", qos=1)
        self._ready.wait(5)

    def _message(self, client, userdata, msg):
        payload = json.loads(msg.payload)
        self.results.append((time.perf_counter(), msg.topic.split("/")[3], payload))
        if self.on_result:
            self.on_result(payload)

    def send(self, action: str, command_id: str, expires_in_s: float | None = 60, lid: bool = True) -> float:
        payload = {"commandId": command_id, "boxId": BOX, "slotIndex": SLOT, "action": action.upper(),
                   "issuedAt": datetime.now(timezone.utc).isoformat()}
        if lid:
            payload.update({"lid": True, "source": "DRONE_DELIVERY"})
        if expires_in_s is not None:
            payload["expiresAt"] = (datetime.now(timezone.utc) + timedelta(seconds=expires_in_s)).isoformat()
        at = time.perf_counter()
        self.client.publish(f"cabinet/{LOCKER}/command/{action}", json.dumps(payload), qos=1)
        return at

    def of(self, command_id: str) -> list:
        return [(t, p) for t, _, p in list(self.results) if p["commandId"] == command_id]

    def wait_final(self, command_id: str, n_final: int = 1, timeout_s: float = 10) -> bool:
        return wait_for(lambda: sum(p["status"] in ("SUCCESS", "FAILED") for _, p in self.of(command_id)) >= n_final,
                        timeout_s)

    def close(self):
        self.client.loop_stop()
        self.client.disconnect()
