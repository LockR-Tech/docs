"""Two partial latencies of the deployed system from field_query_latency.sql.

status -> notification   server side of N3: an order status change (order-service) until the notification record written by
                         notification-service after the RabbitMQ event; one server clock. The way to the phone is missing.
relay  -> result         last part of N2: the relay of CAB-TU01 fires (Pi clock, NTP) until the server records the result.

    python field_latency.py raw.txt
"""
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta

from common import RESULTS, percentile, write_csv

section, data = None, defaultdict(list)
for line in open(sys.argv[1], encoding="utf-8"):
    line = line.strip()
    if line.startswith("## "):
        section = line[3:]
    elif "|" in line and section:
        data[section].append(line.split("|"))
at = datetime.fromisoformat

changes = defaultdict(list)
for order, status, t in data["history"]:
    changes[order].append(at(t))
notes = defaultdict(list)
for order, _, t in data["notifications"]:
    notes[order].append(at(t))
update = []
for order, times in notes.items():
    used = set()
    for t in sorted(times):                                  # a notification belongs to the last change before it
        before = [c for c in changes[order] if c <= t + timedelta(milliseconds=50)]
        if before and max(before) not in used:
            used.add(max(before))
            update.append((t - max(before)).total_seconds())

results = sorted(at(t) for _, _, t in data["result"])
relay = []
for _, t in data["relay"]:
    near = [r for r in results if timedelta(0) <= r - at(t) <= timedelta(seconds=10)]
    if near:
        results.remove(near[0])
        relay.append((near[0] - at(t)).total_seconds())


def stats(v):
    return dict(n=len(v), p50_s=round(percentile(v, 50), 3), p95_s=round(percentile(v, 95), 3), max_s=round(max(v), 3))


out = {"status_to_notification": stats(update), "relay_to_result": stats(relay), "relay_events": len(data["relay"])}
write_csv("field_latency.csv", [{"kind": "status_to_notification", "s": round(x, 4)} for x in sorted(update)]
          + [{"kind": "relay_to_result", "s": round(x, 4)} for x in sorted(relay)])
(RESULTS / "field_latency.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
