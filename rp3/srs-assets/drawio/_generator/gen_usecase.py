"""Use case diagram, A4 portrait, pure monochrome (white ellipses, subtle grey title bar),
8 actors: Guest, Registered User, Customer, Receiver (left);
          Administrator, Locker Technician, Drone Technician, <<System>> System (right).
Pure straight lines directly from each actor to its use cases (no bent elbows).
Trimmed unnecessary UCs (no Bluetooth test, no Kiosk QR login, no Manage IoT Devices, no Extend SLA).
"""
import math
import os
from dio import Diagram
from geom import seg_cross, seg_ellipse

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the drawio/ folder
d = Diagram("02-use-case-diagram")

G, I, E = "gen", "include", "extend"

LEFT = [
    (["guest"], "Sign Up", [("Verify Phone OTP", I), ("Complete Registration", I)]),
    (["guest", "reg"], "Rent Box at Kiosk", [("Verify Email / Phone OTP", I), ("Choose Box &amp; Hours", I), ("Pay at Kiosk (VietQR)", I)]),
    (["reg"], "Sign In", [("Password / Email OTP", G), ("Phone OTP / Google", G), ("Reset Password", E)]),
    (["reg"], "Manage Profile", [("Update Profile", G), ("Change Password", G)]),
    (["reg"], "View Notifications", [("Mark as Read", E), ("View Notification Detail", E)]),
    (["reg"], "Ask AI Assistant", [("View Answer Citations", I), ("View Conversation History", E)]),
    (["cus"], "Search Lockers &amp; Stores", [("View Locker Map", G), ("Get Directions", E), ("View Store Detail", G)]),
    (["cus"], "Send Parcel via Locker", [("Choose Locker &amp; Box", I), ("Apply Voucher", E), ("Extend Storage / Share PIN", E)]),
    (["cus"], "Make Payment", [("Pay by VietQR (SePay)", G), ("Redeem Loyalty Points", E)]),
    (["cus"], "Rent Locker by Hours", [("Extend Rental", E), ("Pay Overdue Fee", E), ("End Rental", E)]),
    (["cus"], "Book Drone Delivery", [("Book Home Pickup", E), ("Track Drone Delivery", E), ("Cancel Drone Order", E)]),
    (["cus"], "Manage My Orders", [("Change Pickup PIN", E), ("Request Refund", E), ("Collect at Counter", E)]),
    (["cus"], "Report Locker Incident", [("Attach Photos", I), ("View My Reports", E)]),
    (["cus"], "Manage Vouchers", [("Claim Voucher", G), ("Redeem Points for Voucher", G)]),
    (["rec"], "Pick Up Parcel", [("Enter PIN at Kiosk", G), ("View Incoming Orders", E), ("Scan QR at Kiosk", G)]),
    (["sys"], "Run Scheduled Jobs", [("Expire Unpaid Orders", I), ("Escalate Overdue Tickets", I), ("Move Overdue to Storage", I)]),
    (["sys"], "Automate IoT &amp; Alerts", [("Execute Cabinet Command", I), ("Send Overdue Reminders", I), ("Open Door-Left-Open Ticket", I)]),
]

RIGHT = [
    (["adm"], "Manage Accounts", [("Create Staff Account", G), ("Assign Roles", G), ("Lock / Unlock Account", G)]),
    (["adm"], "Manage Lockers &amp; Boxes", [("Assign Controller (Pi)", G), ("Assign Technician", G)]),
    (["adm"], "Manage Locker Installation", [("Create Installation Record", G), ("Approve Commissioning", G), ("Return / Cancel Record", G)]),
    (["adm"], "Manage Drones", [("Register Drone Device", G), ("View Drone Logs", G)]),
    (["adm"], "Monitor Orders &amp; Journeys", [("View Order Detail", G), ("Handle Parcel Incidents", G), ("Manage Counter Storage", G)]),
    (["adm"], "Process Refunds", [("Approve Refund", G), ("Upload Transfer Receipt", ("include", "Approve Refund")), ("Reject Refund", G)]),
    (["adm"], "Manage Maintenance", [("Assign Ticket", G), ("Create Inspection Schedule", G), ("Review Inspection Result", G)]),
    (["adm"], "Manage Promotions &amp; Loyalty", [("Create Promotion", G), ("Set Voucher Point Price", G)]),
    (["adm"], "View Dashboard &amp; Reports", [("View Revenue Report", G), ("View Order Statistics", G)]),
    (["adm"], "Configure System", [("Update Business Settings", G), ("Manage Knowledge Base", G), ("Send Notifications", G)]),
    (["lt"], "Install &amp; Commission Locker", [("Pair Controller by QR", I), ("Test Every Box", I), ("Submit for Approval", I)]),
    (["lt"], "Recover Dropped Parcel", [("View Recovery Queue", I), ("Return Parcel to Hub", I)]),
    (["lt"], "Bring Overdue Parcel to Storage", [("Open Box with OTP", I), ("Request Transfer", E), ("Confirm Put into Storage", I)]),
    (["lt", "dt"], "Manage Shift", [("Start Shift", G), ("End Shift", G)]),
    (["lt", "dt"], "Handle Incident Ticket", [("Claim Ticket", I), ("Resolve Ticket", I)]),
    (["lt", "dt"], "Perform Periodic Inspection", [("Fill Checklist", I), ("Create Ticket from Inspection", E)]),
    (["dt"], "Process Drone Order", [("Confirm Loading", I), ("Launch Drone", I), ("Confirm Drone Back at Station", I)]),
    (["dt"], "Manage Drone Fleet", [("Update Drone Status", G), ("Update Battery", G), ("Write Maintenance Note", G)]),
    (["dt"], "Report Parcel Drop", [("Attach Camera Evidence", I), ("Report Failed Flight", E), ("Report Drone Fault", E)]),
]

ACTORS = {
    "guest": "Guest",
    "reg": "Registered User",
    "cus": "Customer",
    "rec": "Receiver",
    "adm": "Administrator",
    "lt": "Locker Technician",
    "dt": "Drone Technician",
    "sys": "&lt;&lt;System&gt;&gt;<br>System",
}

INCLUDES = [
    ("Send Parcel via Locker", "Make Payment"),
    ("Rent Locker by Hours", "Make Payment"),
]

BX0, BX1, BY0, BY1 = 220, 1820, 70, 2020
MW, MH = 194, 48
CWD, CHT = 160, 34
LMX, RMX = 350, 1690
ACT_W, ACT_H = 36, 76
LAX, RAX = 100, 1940

UC = "ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;"
EDGE_GEN = "endArrow=block;endFill=0;endSize=11;html=1;strokeColor=#000000;rounded=0;"
EDGE_DEP = ("endArrow=open;endSize=8;dashed=1;html=1;strokeColor=#000000;fontSize=10;fontColor=#000000;"
            "labelBackgroundColor=#FFFFFF;rounded=0;")
ASSOC = "endArrow=none;html=1;strokeColor=#000000;rounded=0;edgeStyle=none;"
ACTOR_ST = ("shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;"
            "fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;fontSize=13;labelBackgroundColor=#FFFFFF;")

# System boundary + light grey header bar
d.vertex("", BX0, BY0, BX1 - BX0, BY1 - BY0,
         "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;")
d.vertex("DDSLMS - Drone Delivery &amp; Smart Locker Management System", BX0, BY0, BX1 - BX0, 42,
         "rounded=0;whiteSpace=wrap;html=1;fillColor=#E6E6E6;strokeColor=#000000;verticalAlign=middle;fontStyle=1;fontSize=17;fontColor=#000000;")

ell = {}
lines = []


def uc(label, cx, cy, w, h, size):
    vid = d.vertex(label, cx - w / 2, cy - h / 2, w, h, UC + f"fontSize={size};")
    ell[label] = (vid, cx, cy, w / 2, h / 2)
    return vid


def clip(e, q):
    _, cx, cy, rx, ry = e
    dx, dy = q[0] - cx, q[1] - cy
    t = 1 / math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)
    return cx + dx * t, cy + dy * t


def link_child(main, lab, kind):
    a = ell[lab]
    if isinstance(kind, tuple):
        rel_kind, target_name = kind
        b = ell[target_name]
        if rel_kind == I:
            d.edge(b[0], a[0], EDGE_DEP, "&lt;&lt;include&gt;&gt;")
        else:
            d.edge(a[0], b[0], EDGE_DEP, "&lt;&lt;extend&gt;&gt;")
        lines.append(({lab, target_name}, [clip(a, (b[1], b[2])), clip(b, (a[1], a[2]))]))
    else:
        b = ell[main]
        if kind == G:
            d.edge(a[0], b[0], EDGE_GEN)
        elif kind == I:
            d.edge(b[0], a[0], EDGE_DEP, "&lt;&lt;include&gt;&gt;")
        else:
            d.edge(a[0], b[0], EDGE_DEP, "&lt;&lt;extend&gt;&gt;")
        lines.append(({lab, main}, [clip(a, (b[1], b[2])), clip(b, (a[1], a[2]))]))


# Place Left column
l_band = (BY1 - BY0 - 60) / len(LEFT)
left_mains = []
for k, (act_list, main, kids) in enumerate(LEFT):
    cy = BY0 + 52 + l_band * (k + 0.5)
    uc(main, LMX, cy, MW, MH, 13)
    left_mains.append((act_list, main, cy))
    spots = [(250, 0)] if len(kids) == 1 else ([(245, -22), (395, 22)] if len(kids) == 2 else [(245, -28), (445, 0), (245, 28)])
    for (lab, kind), (dx, dy) in zip(kids, spots):
        uc(lab, LMX + dx, cy + dy, CWD, CHT, 11)
    for lab, kind in kids:
        link_child(main, lab, kind)

# Place Right column
r_band = (BY1 - BY0 - 60) / len(RIGHT)
right_mains = []
for k, (act_list, main, kids) in enumerate(RIGHT):
    cy = BY0 + 52 + r_band * (k + 0.5)
    uc(main, RMX, cy, MW, MH, 13)
    right_mains.append((act_list, main, cy))
    spots = [(250, 0)] if len(kids) == 1 else ([(245, -21), (395, 21)] if len(kids) == 2 else [(245, -27), (445, 0), (245, 27)])
    for (lab, kind), (dx, dy) in zip(kids, spots):
        uc(lab, RMX - dx, cy + dy, CWD, CHT, 11)
    for lab, kind in kids:
        link_child(main, lab, kind)

# Inter-UC <<include>> links
for a, b in INCLUDES:
    ea, eb = ell[a], ell[b]
    d.edge(ea[0], eb[0], EDGE_DEP, "&lt;&lt;include&gt;&gt;")
    lines.append(({a, b}, [clip(ea, (eb[1], eb[2])), clip(eb, (ea[1], ea[2]))]))

# Place actors & draw PURE STRAIGHT association lines (no elbows!)
actor_pos = {}


def place_and_connect(mains, side):
    by_actor = {}
    for act_list, main, cy in mains:
        for a in act_list:
            by_actor.setdefault(a, []).append((main, cy, len(act_list) > 1))
    for actor, lst in by_actor.items():
        own = [cy for _, cy, sh in lst if not sh]
        ay = sum(own) / len(own) if own else sum(cy for _, cy, _ in lst) / len(lst)
        ax = LAX if side == "L" else RAX
        aid = d.vertex(ACTORS[actor], ax - ACT_W / 2, ay - ACT_H / 2, ACT_W, ACT_H, ACTOR_ST)
        d._grow(ax - 85, ay - ACT_H / 2, 170, ACT_H + 46)
        actor_pos[actor] = (aid, ax, ay)
        sx = ax + (ACT_W / 2 if side == "L" else -ACT_W / 2)
        for main, cy, _ in lst:
            _, ecx, ecy, erx, ery = ell[main]
            tx = (ecx - erx) if side == "L" else (ecx + erx)
            st = ASSOC + (f"exitX={1 if side == 'L' else 0};exitY=0.45;exitDx=0;exitDy=0;"
                          f"entryX={0 if side == 'L' else 1};entryY=0.5;entryDx=0;entryDy=0;entryPerimeter=0;")
            d.edge(aid, ell[main][0], st)
            lines.append(({main}, [(sx, ay), (tx, ecy)]))


place_and_connect(left_mains, "L")
place_and_connect(right_mains, "R")

# Actor generalizations: shared merged trunk -> ONE single hollow triangle entering Registered User!
GEN = "endArrow=block;endFill=0;endSize=13;html=1;strokeColor=#000000;rounded=0;edgeStyle=none;"
TRUNK_LINE = "endArrow=none;html=1;strokeColor=#000000;rounded=0;edgeStyle=none;"


def gen(child, parent, pts, exit_, entry, style=GEN):
    d.edge(actor_pos[child][0], actor_pos[parent][0], style + exit_ + entry, points=pts)
    for p in pts:
        d._grow(p[0] - 6, p[1] - 6, 12, 12)


gx, gy = actor_pos["guest"][1], actor_pos["guest"][2]
rx_, ry_ = actor_pos["reg"][1], actor_pos["reg"][2]
cx_, cy_ = actor_pos["cus"][1], actor_pos["cus"][2]

# Shared generalization trunk for Customer, Administrator, Locker Technician, Drone Technician -> Registered User
# (No generalization from Registered User -> Guest: Guest stands independently for pre-login flows!)
xr = RAX + ACT_W / 2 + 34
yt = BY0 - 26
xl = 28
yj = ry_
junc_id = d.vertex("", xl - 1, yj - 1, 2, 2, "shape=ellipse;fillColor=#000000;strokeColor=none;")
d._grow(xl - 6, yt - 6, xr - xl + 12, (actor_pos["dt"][2] - yt) + 12)

# Right-side actors merge into ONE shared vertical bus at xr -> top rail yt -> junction
adm_y, lt_y, dt_y = actor_pos["adm"][2], actor_pos["lt"][2], actor_pos["dt"][2]
bus_adm = d.vertex("", xr - 1, adm_y - 1, 2, 2, "shape=ellipse;fillColor=none;strokeColor=none;")
bus_lt  = d.vertex("", xr - 1, lt_y - 1, 2, 2, "shape=ellipse;fillColor=none;strokeColor=none;")
# Horizontal stubs from adm, lt, dt to xr; vertical segments dt->lt->adm; single top path adm->yt->xl->junc
d.edge(actor_pos["dt"][0], bus_lt, TRUNK_LINE + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0.5;entryY=0.5;entryDx=0;entryDy=0;",
       points=[(xr, dt_y)])
d.edge(actor_pos["lt"][0], bus_lt, TRUNK_LINE + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0.5;entryY=0.5;entryDx=0;entryDy=0;")
d.edge(bus_lt, bus_adm, TRUNK_LINE + "exitX=0.5;exitY=0.5;exitDx=0;exitDy=0;entryX=0.5;entryY=0.5;entryDx=0;entryDy=0;")
d.edge(actor_pos["adm"][0], bus_adm, TRUNK_LINE + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0.5;entryY=0.5;entryDx=0;entryDy=0;")
d.edge(bus_adm, junc_id, TRUNK_LINE + "exitX=0.5;exitY=0.5;exitDx=0;exitDy=0;entryX=0.5;entryY=0.5;entryDx=0;entryDy=0;",
       points=[(xr, yt), (xl, yt)])

# Customer merges from below into the exact same junction
d.edge(actor_pos["cus"][0], junc_id, TRUNK_LINE + "exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=0.5;entryY=0.5;entryDx=0;entryDy=0;",
       points=[(xl, cy_)])

# Single hollow-triangle generalization arrow from junction into Registered User!
d.edge(junc_id, actor_pos["reg"][0],
       GEN + f"exitX=0.5;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY={(yj - (ry_ - ACT_H / 2)) / ACT_H:.4f};entryDx=0;entryDy=0;")

# Audit: zero lines through ellipses, zero overlapping ellipses
thru = 0
for owners, pts in lines:
    for lab, (_, cx, cy, rx, ry) in ell.items():
        if lab in owners:
            continue
        if any(seg_ellipse(pts[p], pts[p + 1], cx, cy, rx, ry) for p in range(len(pts) - 1)):
            thru += 1
            print("THROUGH:", owners, lab)
overlap = 0
vals = list(ell.values())
for i in range(len(vals)):
    for j in range(i + 1, len(vals)):
        a, b = vals[i], vals[j]
        if abs(a[1] - b[1]) < a[3] + b[3] and abs(a[2] - b[2]) < a[4] + b[4]:
            if any(((a[1] + a[3] * math.cos(t) - b[1]) / b[3]) ** 2 + ((a[2] + a[4] * math.sin(t) - b[2]) / b[4]) ** 2 < 1
                   for t in (k * math.pi / 36 for k in range(72))):
                overlap += 1
                print("OVERLAP:", a[0], b[0])
print(f"audit — lines through use cases: {thru}, overlapping use cases: {overlap}, total ellipses: {len(ell)}")
assert thru == 0 and overlap == 0
print(d.save(OUT, scale=1.45))
