"""Candidate fixes of C1 and C5 on the cabinet, for laboratory runs only (the iot repository is not modified).

C5  the list of used token nonces survives a restart of the controller;
C1  the memory of executed command IDs survives a restart, and the customer door uses it too. A command that was already
    executed before the restart is never executed again: if the lid position is unknown the answer is a failure, so no
    parcel can be released on a guess.
"""
import json
import os
import threading
import time
from datetime import datetime, timezone

from common import IOT  # noqa: F401  (puts the iot repository on the path through the rigs)
from services.ble_open_token import CLOCK_SKEW_S, ReplayGuard


def _write(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


class PersistentReplayGuard(ReplayGuard):
    """A nonce is written to disk before the box is opened; if it cannot be written the token is refused."""

    def __init__(self, path):
        super().__init__()
        self.path = path
        self._seen = {k: int(v) for k, v in _read(path).items()}

    def claim(self, token, now):
        with self._lock:
            for nonce, exp in list(self._seen.items()):
                if exp + CLOCK_SKEW_S < now:
                    del self._seen[nonce]
            if token.nonce in self._seen:
                return False
            self._seen[token.nonce] = token.expires_at
            try:
                _write(self.path, self._seen)
            except OSError:
                return False
            return True


class CommandJournal:
    def __init__(self, path, keep_s):
        self.path, self.keep_s, self.lock = path, keep_s, threading.Lock()
        self.entries = _read(path)
        self.old = set(self.entries)                 # keys executed by an earlier process

    def get(self, key):
        with self.lock:
            now = time.time()
            for k in [k for k, v in self.entries.items() if now - v["at"] > self.keep_s]:
                del self.entries[k]
            return self.entries.get(key)

    def put(self, key, payload):
        with self.lock:
            self.entries[key] = {"at": time.time(), "payload": payload}
            _write(self.path, self.entries)


def install(service, lid, path, keep_s=3600):
    """Put the journal in front of the product's own handlers of one LockerService."""
    journal = CommandJournal(path, keep_s)
    run_lid, open_door, publish = service._run_drone_lid, service._handle_open_command, service._publish_result

    def again(cab, action, payload):
        service.mqtt.publish(f"cabinet/{cab['id']}/command/{action}/result",
                             json.dumps(dict(payload, duplicate=True, timestamp=datetime.now(timezone.utc).isoformat())), qos=1)

    def lid_command(cab, action, data, slot_index, box_id, lid_):
        command_id = data.get("commandId")
        key = f"{cab['id']}|{action}|{command_id}"
        seen = journal.get(key) if command_id else None
        if seen is not None and key in journal.old:
            if (lid_.status() or {}).get("state") == "UNKNOWN" or seen["payload"] is None:
                publish(cab, action, command_id, slot_index, box_id, "FAILED", "UNKNOWN", "POSITION_UNKNOWN",
                        "command already executed before the restart; lid position unknown", {"duplicate": True})
            else:
                again(cab, action, seen["payload"])
            return
        if command_id and seen is None:
            journal.put(key, None)                   # written before the motor can move
        run_lid(cab, action, data, slot_index, box_id, lid_)

    done = service._drone_lid_done

    def lid_done(key, payload):
        done(key, payload)
        journal.put("|".join(str(k) for k in key), payload)

    def door_command(cab, data):
        slot, _ = service._resolve_slot(cab, data)
        if data.get("lid") is True or (slot is not None and service._lid_for(data, slot)):
            return open_door(cab, data)
        command_id = data.get("commandId")
        key = f"{cab['id']}|door|{command_id}"
        seen = journal.get(key) if command_id else None
        if seen is not None:
            if seen["payload"] is None:
                publish(cab, "open", command_id, None, data.get("boxId"), "FAILED", "UNKNOWN", "INTERRUPTED",
                        "command was interrupted by a restart", {"duplicate": True})
            else:
                again(cab, "open", seen["payload"])
            return
        if command_id:
            journal.put(key, None)
        captured = []

        def capture(*a, **kw):
            p = publish(*a, **kw)
            captured.append(p)
            return p
        service._publish_result = capture
        try:
            open_door(cab, data)
        finally:
            service._publish_result = publish
        if command_id and captured:
            journal.put(key, captured[-1])

    service._run_drone_lid, service._drone_lid_done, service._handle_open_command = lid_command, lid_done, door_command
    return journal
