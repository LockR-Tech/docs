"""E1 (challenge C1): do repeated, late or redundant lid commands activate the motor again?

    python e1_duplicate_command.py [runs] [FIXED]
"""
import sys
import time
import uuid

from cabinet_rig import Backend, Cabinet, configure
from common import percentile, wait_for, write_csv, write_manifest
from mini_broker import MiniBroker

PORT = 18831
RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
VARIANTS = ("FULL", "NO_ID", "NO_POSITION", "NO_EXPIRY", "NONE")
ONLY = sys.argv[2] if len(sys.argv) > 2 else None            # e.g. FIXED: the candidate fix, written to e1_runs_fixed.csv


def settle(be, cab, cid, n):
    """Wait until every sent copy has been answered and the cabinet's single hardware worker is idle."""
    wait_for(lambda: len(be.of(cid)) >= n, 10)
    for _ in range(3):
        cab.service._executor.submit(lambda: None).result(timeout=10)
        time.sleep(0.05)


def t1_single(be, variant):
    cab = Cabinet(variant)
    cid = f"t1-{uuid.uuid4().hex}"
    sent = be.send("open", cid)
    be.wait_final(cid)
    first = be.of(cid)[0][0] - sent
    total = [t for t, p in be.of(cid) if p["status"] == "SUCCESS"][0] - sent
    out = (1, len(cab.lid.activations), 1, first * 1000, total * 1000)
    cab.close()
    return out


def t2_same_id_five_times(be, variant):
    cab = Cabinet(variant)
    cid = f"t2-{uuid.uuid4().hex}"
    for _ in range(5):
        sent = be.send("open", cid)
    be.wait_final(cid)
    settle(be, cab, cid, 6)          # ACCEPTED + SUCCESS of the first copy, one answer for each of the other four
    last = be.of(cid)[-1][0] - sent
    out = (5, len(cab.lid.activations), 1, last * 1000, None)
    cab.close()
    return out


def t3_expired(be, variant):
    cab = Cabinet(variant)
    cid = f"t3-{uuid.uuid4().hex}"
    sent = be.send("open", cid, expires_in_s=-5)
    be.wait_final(cid)
    out = (1, len(cab.lid.activations), 0, (be.of(cid)[0][0] - sent) * 1000, None)
    cab.close()
    return out


def t4_already_open_new_id(be, variant):
    cab = Cabinet(variant)
    first, second = f"t4a-{uuid.uuid4().hex}", f"t4b-{uuid.uuid4().hex}"
    be.send("open", first)
    be.wait_final(first)
    sent = be.send("open", second)
    be.wait_final(second)
    out = (2, len(cab.lid.activations), 1, (be.of(second)[0][0] - sent) * 1000, None)
    cab.close()
    return out


def t5_resend_after_restart(be, variant, keep_position=True):
    cab = Cabinet(variant)
    cid = f"t5-{uuid.uuid4().hex}"
    be.send("open", cid)
    be.wait_final(cid)
    cab.restart(keep_position)
    n = len(be.of(cid))
    sent = be.send("open", cid)
    wait_for(lambda: sum(p["status"] in ("SUCCESS", "FAILED") for _, p in be.of(cid)[n:]) >= 1, 10)
    out = (2, len(cab.lid.activations), 1, (be.of(cid)[n][0] - sent) * 1000, None)
    cab.close()
    return out


def t6_restart_position_unknown(be, variant):
    return t5_resend_after_restart(be, variant, keep_position=False)


def t7_restart_position_unknown_expired(be, variant):
    cab = Cabinet(variant)
    cid = f"t7-{uuid.uuid4().hex}"
    be.send("open", cid)
    be.wait_final(cid)
    cab.restart(keep_position=False)
    n = len(be.of(cid))
    sent = be.send("open", cid, expires_in_s=-1)
    wait_for(lambda: sum(p["status"] in ("SUCCESS", "FAILED") for _, p in be.of(cid)[n:]) >= 1, 10)
    out = (2, len(cab.lid.activations), 1, (be.of(cid)[n][0] - sent) * 1000, None)
    cab.close()
    return out


def t8_customer_door_same_id(be, variant):
    """Outside the lid guard: the same customer-door command (relay) five times."""
    cab = Cabinet(variant)
    cid = f"t8-{uuid.uuid4().hex}"
    for _ in range(5):
        sent = be.send("open", cid, lid=False)
    be.wait_final(cid, n_final=5)
    out = (5, cab.relay_pulses(), 1, (be.of(cid)[0][0] - sent) * 1000, None)
    cab.close()
    return out


SCENARIOS = {
    "T1 one valid command": t1_single,
    "T2 same command ID sent 5 times": t2_same_id_five_times,
    "T3 expired command": t3_expired,
    "T4 new command, lid already open": t4_already_open_new_id,
    "T5 resent after restart, position kept": t5_resend_after_restart,
    "T6 resent after restart, position lost": t6_restart_position_unknown,
    "T7 as T6 but command expired": t7_restart_position_unknown_expired,
    "T8 customer door, same ID 5 times": t8_customer_door_same_id,
}


def main():
    started = time.time()
    configure(PORT)
    broker = MiniBroker(port=PORT).start()
    be = Backend(PORT)
    rows = []
    for name, fn in SCENARIOS.items():
        for variant in ((ONLY,) if ONLY else ("FULL",) if name.startswith("T8") else VARIANTS):
            for run in range(RUNS):
                received, executed, expected, latency_ms, total_ms = fn(be, variant)
                rows.append({"scenario": name, "variant": variant, "run": run + 1, "commands_received": received,
                             "activations": executed, "expected_activations": expected,
                             "extra_activations": max(0, executed - expected),
                             "response_ms": round(latency_ms, 3),
                             "open_total_ms": "" if total_ms is None else round(total_ms, 1)})
            part = [r for r in rows if r["scenario"] == name and r["variant"] == variant]
            lat = [r["response_ms"] for r in part]
            print(f"{name:42s} {variant:12s} received {sum(r['commands_received'] for r in part):4d} "
                  f"activations {sum(r['activations'] for r in part):4d} "
                  f"extra {sum(r['extra_activations'] for r in part):4d} "
                  f"p50 {percentile(lat, 50):6.1f} ms p95 {percentile(lat, 95):6.1f} ms", flush=True)
    suffix = f"_{ONLY.lower()}" if ONLY else ""
    write_csv(f"e1_runs{suffix}.csv", rows)
    write_manifest(f"e1{suffix}", started, runs_per_cell=RUNS, broker="mini_broker.py (loopback, QoS 1)",
                   lid="400 steps at 4000 steps/s on simulated GPIO")
    be.close()
    broker.stop()


if __name__ == "__main__":
    main()
