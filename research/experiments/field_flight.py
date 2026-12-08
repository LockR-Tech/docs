"""One drone delivery to CAB-TU01 from field_query_flight.sql: time line on both clocks and the delays measured from it.

    python field_flight.py flight_raw.txt      -> results/field_flight.json

Server times are written by the services on the VM; device times are the time stamps that the drone Pi and the cabinet Pi put
into their messages (both synchronised by NTP). A delay between the two clocks includes their offset.
"""
import json
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from common import RESULTS

LOCAL = timezone(timedelta(hours=7))
section, data = None, defaultdict(list)
for line in open(sys.argv[1], encoding="utf-8"):
    line = line.rstrip("\r\n")
    if line.startswith("## "):
        section = line[3:]
    elif "|" in line and section:
        data[section].append(line.split("|"))
data = {k: v[1:] for k, v in data.items()}          # first row of every section is the header


def utc(text):
    """Server columns are UTC without zone, device stamps are ISO with +00:00."""
    t = datetime.fromisoformat(text)
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def local(t, digits=2):
    return t.astimezone(LOCAL).strftime("%H:%M:%S.%f")[:9 + digits]


def sec(a, b):
    return round((b - a).total_seconds(), 2)


order = data["order"][0]
mission = data["mission"][0]
session = data["session"][0]
history = [(s, src, utc(t)) for s, src, t in data["history"]]
comm = [dict(type=r[0], server=utc(r[2]), retry=int(r[3] or 0), device=utc(r[5]) if r[5] else None, status=r[6],
             confirm=r[8], revs=r[9], duplicate=r[10], method=r[11], released=utc(r[12]) if r[12] else None,
             release_s=r[13], distance=r[14], frames=r[15], stable_s=r[16]) for r in data["comm"]]
cabinet = [dict(action=r[0], device=utc(r[3]), server=utc(r[4])) for r in data["cabinet"]]


def first(kind, **match):
    return next(c for c in comm if c["type"] == kind and all(c[k] == v for k, v in match.items()))


launch = next(t for s, _, t in history if s == "LAUNCHING")
simulated = [(s, t) for s, src, t in history if src == "DRONE_SIMULATED"]
marker = first("MARKER_DETECTED")
opens = [c for c in comm if c["type"] == "OPEN_LID_REQUESTED"]
accepted, opened = first("LID_OPEN_ACCEPTED"), first("LID_OPENED")
drop_order, drop_done = first("DROP_PHASE_STARTED"), first("DROP_PHASE_COMPLETED")
closes = [c for c in comm if c["type"] == "CLOSE_LID_REQUESTED"]
close_acc, closed = first("LID_CLOSE_ACCEPTED"), first("LID_CLOSED")
servo = drop_done["released"]
box = next(c for c in cabinet if c["action"] == "BOX_OPEN")
done = next(t for s, _, t in history if s == "COMPLETED")

drone_msgs = [c for c in comm if c["type"] in ("TARGET_REQUEST", "MARKER_DETECTED", "DROP_PHASE_COMPLETED")]
drone_delay = sorted(sec(c["device"], c["server"]) for c in drone_msgs)
cabinet_msgs = [c for c in comm if c["type"] in ("LID_OPEN_ACCEPTED", "LID_OPENED", "LID_OPEN_RESULT", "LID_CLOSE_ACCEPTED",
                                                   "LID_CLOSED", "LID_CLOSE_RESULT")]
track = [dict(source=r[0], stage=r[1], n=int(r[2]), with_altitude=int(r[5]), with_battery=int(r[6])) for r in data["track"]]
track_all = [dict(source=r[0], n=int(r[1]), orders=int(r[2]), first=r[3][:10], last=r[4][:10]) for r in data["track all"]]

rows = [
    ("launch", "server", None, launch),
    ("simulated stages", "server simulator", None, simulated[0][1]),
    ("marker", "drone", marker["device"], marker["server"]),
    ("open command", "server", None, opens[0]["server"]),
    ("cabinet accepted", "cabinet", accepted["device"], accepted["server"]),
    ("lid fully open", "cabinet", opened["device"], opened["server"]),
    ("release ordered", "server", None, drop_order["server"]),
    ("servo opened", "drone", servo, drop_done["server"]),
    ("close command", "server", None, closes[0]["server"]),
    ("lid closed", "cabinet", closed["device"], closed["server"]),
    ("box opened for the receiver", "cabinet", box["device"], box["server"]),
]
out = {
    "date": launch.astimezone(LOCAL).date().isoformat(),
    "order_id": int(order[0]), "order_code": order[1], "fulfillment_mode": order[2], "order_status": order[3],
    "drone": mission[0], "parcel_g": int(mission[2]), "battery_at_launch": int(mission[3]),
    "locker_id": int(session[2]), "session_mode": session[0],
    # the servo time travels in the completion message, sent after the servo hold: no transmission delay for that row
    "timeline": [dict(step=s, recorded_by=by, device=local(d) if d else "", server=local(t),
                      delay_s=sec(d, t) if d and s != "servo opened" else None) for s, by, d, t in rows],
    "simulated_stages": [dict(stage=s, after_launch_s=sec(launch, t)) for s, t in simulated],
    "launch_to_marker_s": sec(launch, marker["server"]),
    "marker": {"distance_m": float(marker["distance"]), "stable_frames": int(marker["frames"]), "stable_s": float(marker["stable_s"])},
    "marker_to_open_command_s": sec(marker["server"], opens[0]["server"]),
    "open_commands": len(opens), "close_commands": len(closes),
    "command_to_accepted_device_s": sec(opens[0]["server"], accepted["device"]),
    "lid_open_travel_device_s": sec(accepted["device"], opened["device"]),
    "lid_close_travel_device_s": sec(close_acc["device"], closed["device"]),
    "revolutions": float(opened["revs"]), "confirmation": opened["confirm"],
    "cabinet_to_server_s": {c["type"]: sec(c["device"], c["server"]) for c in cabinet_msgs},
    "cabinet_log_open_delay_s": sec(cabinet[0]["device"], cabinet[0]["server"]),
    "server_open_to_servo_s": sec(opened["server"], servo),
    "release_order_to_servo_s": sec(drop_order["server"], servo),
    "device_open_to_servo_s": sec(opened["device"], servo),
    "release_after_open": servo > opened["device"] and servo > opened["server"],
    "release_duration_s": float(drop_done["release_s"]), "release_method": drop_done["method"],
    "marker_to_servo_s": sec(marker["server"], servo),
    "drone_to_server_s": {"n": len(drone_delay), "min": drone_delay[0], "median": round(st.median(drone_delay), 2),
                          "max": drone_delay[-1]},
    "ready_to_collected_s": sec(next(t for s, _, t in history if s == "READY_FOR_PICKUP"), done),
    "track": track, "track_points": sum(t["n"] for t in track),
    "track_points_from_drone": sum(t["n"] for t in track if t["source"] != "DRONE_SIMULATED"),
    "track_all": track_all,
    "track_all_from_drone": sum(t["n"] for t in track_all if t["source"] != "DRONE_SIMULATED"),
    # every drone session at this cabinet that belongs to an order (lid tests have none), by the order's fulfilment mode
    "cabinet_sessions": [dict(order_mode=r[0], sessions=int(r[1]), delivered=int(r[2]), first=r[3], last=r[4])
                         for r in data["sessions by order mode"]],
}
(RESULTS / "field_flight.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=1, ensure_ascii=False))
