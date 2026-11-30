"""E5a (challenge C5): the single-use Bluetooth open token, checked by the cabinet's own verifier (offline).

Tokens are signed here with a throw-away Ed25519 key in the format of docs/01-overview/ble-open-contract.md.

    python e5_ble_token.py [n] [FIXED]
"""
import os
import random
import struct
import sys
import tempfile
import threading
import time

from common import IOT, percentile, write_csv, write_manifest

sys.path.insert(0, str(IOT))

import logging                                                          # noqa: E402

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402
from services.ble_open_token import ReplayGuard, TokenError, verify     # noqa: E402

logging.disable(logging.CRITICAL)

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
FIXED = len(sys.argv) > 2 and sys.argv[2] == "FIXED"           # used nonces kept on disk (candidate_fix.py)
LOCKER = 7
KEY, OTHER_KEY = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
PUB = KEY.public_key()
RNG = random.Random(20261130)


def token(locker=LOCKER, box=3, user=42, ttl=120, key=KEY, version=1, now=None):
    now = time.time() if now is None else now
    body = struct.pack(">BIHQI8s", version, locker, box, user, int(now + ttl), os.urandom(8))
    return body + key.sign(body)


# iot after the fix of 30/11/2026: ReplayGuard(path) keeps used nonces on disk; before it, FIXED uses candidate_fix.py.
PRODUCT_PATH = "path" in __import__("inspect").signature(ReplayGuard.__init__).parameters


def new_guard():
    if not FIXED:
        return ReplayGuard()
    path = os.path.join(tempfile.mkdtemp(prefix="e5a-"), "nonces.json")
    if PRODUCT_PATH:
        return ReplayGuard(path)
    from candidate_fix import PersistentReplayGuard
    return PersistentReplayGuard(path)


def restarted(guard):
    """The guard of a new controller process: empty in RAM, reloaded from disk with the fix."""
    if not FIXED:
        return ReplayGuard()
    return ReplayGuard(guard._path) if PRODUCT_PATH else type(guard)(guard.path)


def attempt(data, guard, now=None):
    """(accepted, code, milliseconds)"""
    t = time.perf_counter()
    try:
        verify(data, PUB, LOCKER, guard, now)
        code, ok = "ACCEPTED", True
    except TokenError as e:
        code, ok = e.code, False
    return ok, code, (time.perf_counter() - t) * 1000


def valid(g):
    return [attempt(token(), g)]


def reuse(g):
    t = token()
    attempt(t, g)
    return [attempt(t, g)]


def reuse_20_threads(g):
    """The same valid token presented 20 times at the same instant: at most one may open the box."""
    t, out, start = token(), [], threading.Barrier(20)

    def run():
        start.wait()
        out.append(attempt(t, g))
    threads = [threading.Thread(target=run) for _ in range(20)]
    [x.start() for x in threads]
    [x.join() for x in threads]
    return out


def expired(g):
    return [attempt(token(ttl=-31), g)]                      # beyond the 30 s clock tolerance


def lifetime_too_long(g):
    return [attempt(token(ttl=3600), g)]


def wrong_locker(g):
    return [attempt(token(locker=8), g)]


def forged_key(g):
    return [attempt(token(key=OTHER_KEY), g)]


def bit_flip(g):
    """One random bit changed anywhere in the 91 bytes."""
    t = bytearray(token())
    i = RNG.randrange(len(t) * 8)
    t[i // 8] ^= 1 << (i % 8)
    return [attempt(bytes(t), g)]


def other_box(g):
    """Valid signature re-used for another box number (bytes 5-6 rewritten)."""
    t = bytearray(token(box=3))
    t[5:7] = struct.pack(">H", 4)
    return [attempt(bytes(t), g)]


def random_bytes(g):
    return [attempt(os.urandom(91), g)]


def wrong_length(g):
    return [attempt(os.urandom(RNG.choice([0, 1, 27, 90, 92, 200])), g)]


def reuse_after_restart(g):
    """Same token after the controller process restarted within the token lifetime (the used-nonce list is in RAM)."""
    t = token()
    attempt(t, g)
    return [attempt(t, restarted(g))]


def reuse_after_restart_and_expiry(g):
    """As above, but the token lifetime and the 30 s clock tolerance have passed."""
    t = token()
    attempt(t, g)
    return [attempt(t, restarted(g), now=time.time() + 151)]


SCENARIOS = {                                                # name: (function, openings allowed per run)
    "A1 valid token": (valid, 1),
    "A2 token reused": (reuse, 0),
    "A3 same token, 20 simultaneous": (reuse_20_threads, 1),
    "A4 expired token": (expired, 0),
    "A5 lifetime over 600 s": (lifetime_too_long, 0),
    "A6 token of another locker": (wrong_locker, 0),
    "A7 signed with another key": (forged_key, 0),
    "A8 one bit changed": (bit_flip, 0),
    "A9 box number rewritten": (other_box, 0),
    "A10 random 91 bytes": (random_bytes, 0),
    "A11 wrong length": (wrong_length, 0),
    "A12 reused after restart, in lifetime": (reuse_after_restart, 0),
    "A13 reused after restart, expired": (reuse_after_restart_and_expiry, 0),
}


def main():
    started, rows = time.time(), []
    for name, (fn, allowed) in SCENARIOS.items():
        for run in range(N):
            res = fn(new_guard())
            opened = sum(ok for ok, _, _ in res)
            for ok, code, ms in res:
                rows.append({"scenario": name, "run": run + 1, "accepted": int(ok), "code": code,
                             "verify_ms": round(ms, 4), "allowed_per_run": allowed, "opened_in_run": opened})
        part = [r for r in rows if r["scenario"] == name]
        runs = {}
        for r in part:
            runs[r["run"]] = r["opened_in_run"]
        wrong = sum(max(0, o - allowed) for o in runs.values())
        codes = sorted({r["code"] for r in part})
        ms = [r["verify_ms"] for r in part]
        print(f"{name:34s} attempts {len(part):5d} opened {sum(runs.values()):4d} unauthorised {wrong:3d} "
              f"p50 {percentile(ms, 50):.3f} ms p95 {percentile(ms, 95):.3f} ms {codes}")
    suffix = "_fixed" if FIXED else ""
    write_csv(f"e5a_attempts{suffix}.csv", rows)
    write_manifest(f"e5a{suffix}", started, runs_per_scenario=N)


if __name__ == "__main__":
    main()
