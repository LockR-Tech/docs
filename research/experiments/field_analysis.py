"""Turns the output of field_query.sql into results/field_cab_tu01.csv (one row per real lid session) and a summary."""
import csv
import json
import statistics as st
import sys
from datetime import datetime, timezone

from common import RESULTS, percentile, write_csv

sessions, events, part = {}, {}, None
for line in open(sys.argv[1], encoding="utf-8"):
    line = line.rstrip("\r\n")
    if line.startswith("## "):
        part = line[3:]
        continue
    f = line.split("|")
    if not f[0].isdigit():
        continue
    if part == "sessions":
        sessions[int(f[0])] = dict(mode=f[1], state=f[2], created=datetime.fromisoformat(f[3]).replace(tzinfo=timezone.utc),
                                   error=f[6])
    elif part and part.startswith("one line"):
        events.setdefault(int(f[0]), []).append(dict(type=f[1], t=float(f[3]), retry=int(f[4] or 0), error=f[5],
                                                     method=f[6], confirm=f[7], released=f[8], revs=f[9]))

rows = []
for n, s in sessions.items():
    ev = events.get(n, [])

    def at(kind, field="t"):
        return next((e[field] for e in ev if e["type"] == kind), "")
    req, acc, opened = at("OPEN_LID_REQUESTED"), at("LID_OPEN_ACCEPTED"), at("LID_OPENED")
    start, done = at("DROP_PHASE_STARTED"), at("DROP_PHASE_COMPLETED")
    released = at("DROP_PHASE_COMPLETED", "released")
    rel = ""
    if released:
        rel = round((datetime.fromisoformat(released) - s["created"]).total_seconds(), 2)
    rows.append(dict(
        n=n, date=s["created"].date().isoformat(), mode=s["mode"], state=s["state"], error=s["error"],
        open_requested_s=req, accepted_s=acc, lid_opened_s=opened, release_ordered_s=start, servo_open_s=rel,
        drop_reported_s=done, close_requested_s=at("CLOSE_LID_REQUESTED"), lid_closed_s=at("LID_CLOSED"),
        confirmation=at("LID_OPENED", "confirm"), revolutions=at("LID_OPENED", "revs"),
        release_method=at("DROP_PHASE_COMPLETED", "method"),
        request_to_accepted_s=round(acc - req, 2) if acc != "" and req != "" else "",
        request_to_opened_s=round(opened - req, 2) if opened != "" and req != "" else "",
        opened_to_servo_s=round(rel - opened, 2) if rel != "" and opened != "" else "",
        order_correct=int(opened != "" and (start == "" or start > opened) and (rel == "" or rel > opened)
                          and (done == "" or done > opened)) if s["state"] != "LID_OPEN_FAILED" else ""))
write_csv("field_cab_tu01.csv", rows)

new = [r for r in rows if r["n"] >= 7]
full = [r for r in new if r["revolutions"] == "36.0" and r["request_to_opened_s"] != "" and r["request_to_opened_s"] < 30]
servo = [r for r in new if r["release_method"] == "SERVO"]
acc = [r["request_to_accepted_s"] for r in new if r["request_to_accepted_s"] != ""]
summary = {
    "sessions": len(rows),
    "before_2026_11_04": {k: sum(r["state"] == k for r in rows if r["n"] < 7) for k in ("READY_FOR_PICKUP", "LID_OPEN_FAILED")},
    "before_opened_without_confirmation": sum(r["n"] < 7 and r["lid_opened_s"] != "" and r["confirmation"] == "" for r in rows),
    "before_request_to_opened_s": [r["request_to_opened_s"] for r in rows if r["n"] < 7 and r["request_to_opened_s"] != ""],
    "from_2026_11_04": len(new), "from_2026_11_04_completed": sum(r["state"] != "LID_OPEN_FAILED" for r in new),
    "confirmed_step_count": sum(r["confirmation"] == "STEP_COUNT" for r in new),
    "order_correct": sum(r["order_correct"] == 1 for r in new),
    "already_open_answers": sum(r["accepted_s"] == "" for r in new),
    "full_travel_at_final_speed": {"n": len(full), "median_s": st.median(r["request_to_opened_s"] for r in full),
                                   "min_s": min(r["request_to_opened_s"] for r in full),
                                   "max_s": max(r["request_to_opened_s"] for r in full)},
    "request_to_accepted_s": {"n": len(acc), "median": st.median(acc), "p95": round(percentile(acc, 95), 2), "max": max(acc)},
    "servo_sessions": len(servo), "opened_to_servo_s": {"min": min(r["opened_to_servo_s"] for r in servo),
                                                        "median": st.median(r["opened_to_servo_s"] for r in servo),
                                                        "max": max(r["opened_to_servo_s"] for r in servo)},
}
(RESULTS / "field_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
