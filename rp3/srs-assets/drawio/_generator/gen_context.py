"""Context diagram (DFD level 0) of DDSLMS.

Exported only when no flow line crosses another line or an entity, and every data-flow label sits on its own line
without touching any other line, label or entity (labels may wrap word by word to fit).
"""
import math
import os
from dio import Diagram
from geom import seg_box, bezier, polylines_cross

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the drawio/ folder
d = Diagram("01-context-diagram")
CX, CY, R = 900, 700, 280
SPAN = 132          # straight left/right flows hit the circle within CY ± SPAN
ENT = "rounded=0;whiteSpace=wrap;html=1;fontSize=14;strokeColor=#000000;fillColor=#FFFFFF;fontColor=#000000;"
STRAIGHT = ("endArrow=classic;endFill=1;html=1;rounded=0;fontSize=12;strokeColor=#000000;fontColor=#000000;"
            "verticalAlign=bottom;labelBackgroundColor=none;spacingBottom=1;")
CURVED = "curved=1;endArrow=classic;endFill=1;html=1;fontSize=11;strokeColor=#000000;fontColor=#000000;labelBackgroundColor=#FFFFFF;"
CHAR_W, LINE_H = 6.5, 14.5

sys_id = d.vertex("Drone Delivery and Smart Locker<br>Management System<br>(DDSLMS)", CX - R, CY - R, 2 * R, 2 * R,
                  "ellipse;whiteSpace=wrap;html=1;aspect=fixed;fontSize=18;fontStyle=1;strokeColor=#000000;fillColor=#FFFFFF;")
labels = []     # label rectangles already placed
lines = []      # (owner entity id, polyline) of every drawn line
boxes = []      # (id, (x, y, w, h))
pending = []    # curved flows whose label is placed after every line exists


def rel(px, py):
    return (px - (CX - R)) / (2 * R), (py - (CY - R)) / (2 * R)


def side(name, x, flows, left):
    top, height, w = CY - 165, 330, 130
    eid = d.vertex(name, x, top, w, height, ENT + "fontSize=15;")
    boxes.append((eid, (x, top, w, height)))
    n = len(flows)
    for i, (label, inbound) in enumerate(flows):
        y = CY - SPAN + i * (2 * SPAN) / (n - 1)
        dx = math.sqrt(R * R - (y - CY) ** 2)
        px = CX - dx if left else CX + dx
        ex = 1 if left else 0
        ey = (y - top) / height
        rx, ry = rel(px, y)
        ent = (x + w, y) if left else (x, y)
        lines.append((eid, [ent, (px, y)]))
        if inbound:
            st = STRAIGHT + f"exitX={ex};exitY={ey:.4f};exitDx=0;exitDy=0;entryX={rx:.4f};entryY={ry:.4f};entryDx=0;entryDy=0;entryPerimeter=0;"
            d.edge(eid, sys_id, st, label)
        else:
            st = STRAIGHT + f"exitX={rx:.4f};exitY={ry:.4f};exitDx=0;exitDy=0;exitPerimeter=0;entryX={ex};entryY={ey:.4f};entryDx=0;entryDy=0;"
            d.edge(sys_id, eid, st, label)


# safe arc for curved flows: away from where the straight flows land
LIMIT = math.degrees(math.asin(SPAN / R)) + 6


def ring(entities, y, top):
    flows = []
    for name, x, w, fl in entities:
        eid = d.vertex(name, x, y, w, 62, ENT)
        boxes.append((eid, (x, y, w, 62)))
        for j, f in enumerate(fl):
            flows.append((eid, x, w, len(fl), j, f))
    n = len(flows)
    a0, a1 = (180 + LIMIT, 360 - LIMIT) if top else (180 - LIMIT, LIMIT)
    for k, (eid, x, w, cnt, j, (label, inbound)) in enumerate(flows):
        ang = math.radians(a0 + (a1 - a0) * k / (n - 1))
        px, py = CX + R * math.cos(ang), CY + R * math.sin(ang)
        exr = (j + 1) / (cnt + 1)
        sx, sy = x + w * exr, y + (62 if top else 0)
        dist = math.hypot(px - sx, py - sy)
        best = None
        # control point on the radial line through the landing point: the flow arrives square to the circle
        for f in (0.45, 0.35, 0.55, 0.25, 0.65, 0.15, 0.75, 0.05):
            c = (CX + (R + f * dist) * math.cos(ang), CY + (R + f * dist) * math.sin(ang))
            poly = bezier((sx, sy), c, (px, py))
            clash = any(polylines_cross(poly, other) for _, other in lines)
            clash = clash or any(seg_box(poly[i], poly[i + 1], bx, 1.0)
                                 for i in range(len(poly) - 1) for bid, bx in boxes if bid != eid)
            if not clash:
                best = (c, poly)
                break
        if best is None:
            raise SystemExit(f"cannot place flow '{label}' without a crossing")
        c, poly = best
        lines.append((eid, poly))
        pending.append((eid, poly, c, rel(px, py), exr, 1 if top else 0, label, inbound))


def wrap(text, width):
    out, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            out.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    out.append(cur)
    return out


def free(rect, own_poly):
    x, y, w, h = rect
    if any(r[0] - 8 < x + w and x < r[0] + r[2] + 8 and r[1] - 6 < y + h and y < r[1] + r[3] + 6 for r in labels):
        return False
    if any(bx[0] - 5 < x + w and x < bx[0] + bx[2] + 5 and bx[1] - 16 < y + h and y < bx[1] + bx[3] + 16 for _, bx in boxes):
        return False
    for px_ in (x, x + w, x + w / 2):
        for py_ in (y, y + h, y + h / 2):
            if (px_ - CX) ** 2 + (py_ - CY) ** 2 < (R + 20) ** 2:
                return False
    for _, poly in lines:
        if poly is own_poly:
            continue
        if any(seg_box(poly[i], poly[i + 1], rect, 2.5) for i in range(len(poly) - 1)):
            return False
    return True


def place_labels():
    # Center-outward search [0.50 -> 0.22..0.78]: keeps every label well away from arrowheads and box borders
    fracs = [0.50]
    for step in range(1, 15):
        d_ = round(step * 0.02, 2)
        if 0.50 - d_ >= 0.22:
            fracs.append(round(0.50 - d_, 2))
        if 0.50 + d_ <= 0.78:
            fracs.append(round(0.50 + d_, 2))
    for eid, poly, c, cr, exr, ey, label, inbound in pending:
        text = label.replace("&amp;", "&")
        chosen = None
        for width in (26, 20, 15, 12, 10, 8):
            parts = wrap(text, width)
            lw = CHAR_W * max(len(p) for p in parts) + 10
            lh = LINE_H * len(parts) + 4
            for frac in fracs:
                q = poly[int(round((1 - frac) * (len(poly) - 1)))]
                rect = (q[0] - lw / 2, q[1] - lh / 2, lw, lh)
                if free(rect, poly):
                    chosen = (frac, parts, rect)
                    break
            if chosen:
                break
        if chosen is None:
            q = poly[len(poly) // 2]
            raise SystemExit(f"no free spot for label '{label}' (curve mid {q[0]:.0f},{q[1]:.0f}, {len(poly)} pts)")
        frac, parts, rect = chosen
        labels.append(rect)
        value = "<br>".join(p.replace("&", "&amp;") for p in parts)
        lx = 1 - 2 * (1 - frac)     # draw.io label x: -1 = source end, +1 = target end
        if inbound:
            st = CURVED + f"exitX={exr:.4f};exitY={ey};exitDx=0;exitDy=0;entryX={cr[0]:.4f};entryY={cr[1]:.4f};entryDx=0;entryDy=0;entryPerimeter=0;"
            d.edge(eid, sys_id, st, value, points=[c], label_x=-lx)   # source = entity
        else:
            st = CURVED + f"exitX={cr[0]:.4f};exitY={cr[1]:.4f};exitDx=0;exitDy=0;exitPerimeter=0;entryX={exr:.4f};entryY={ey};entryDx=0;entryDy=0;"
            d.edge(sys_id, eid, st, value, points=[c], label_x=lx)


side("Customer", 185, [
    ("Login Credentials &amp; Email OTP", True), ("Account Profile", False),
    ("Locker Search Criteria", True), ("Lockers &amp; Available Boxes", False),
    ("Send &amp; Rental Order Details", True), ("Drone Delivery Order Details", True), ("VietQR Payment Information", False),
    ("Pickup PIN &amp; QR Code", False), ("Order Status &amp; Drone Position", False), ("Counter Pickup Status &amp; Map", False),
    ("Pickup Delegation &amp; PIN Change", True),
    ("Fault Report", True), ("Refund Request", True), ("Loyalty Points &amp; Vouchers", False), ("Assistant Question", True),
    ("Answer with Citations", False), ("Rating &amp; Complaint", True),
], left=True)
side("Administrator", 1485, [
    ("Login Credentials &amp; Email OTP", True), ("Dashboard &amp; Revenue Reports", False),
    ("User &amp; Staff Account Data", True), ("Store, Locker &amp; Box Data", True),
    ("Controller &amp; Technician Assignments", True), ("Drone &amp; Device Data", True), ("Orders &amp; Drone Journeys", False),
    ("Maintenance Schedules &amp; Inspection Reviews", True), ("Refund Decisions", True), ("Dropped Parcel Resolutions", True),
    ("Storage Confirm, Reassign &amp; Handover", True),
    ("Promotion &amp; Loyalty Data", True), ("Business Settings", True), ("Bluetooth Test Permissions", True),
    ("Knowledge Base Documents", True), ("Cabinet Control Logs", False), ("Feedback &amp; Complaints", False),
], left=False)

ring([
    ("Receiver", 120, 165, [("Pickup PIN &amp; QR Code", True), ("Incoming Order Notifications", False)]),
    ("Locker Technician", 315, 370, [("Ticket Claims &amp; Repair Results", True), ("Install &amp; Inspection Results", True),
                                     ("Parcel Recovery Results", True), ("Storage Photos &amp; Transfers", True),
                                     ("Tickets, Schedules &amp; OTP", False)]),
    ("Drone Technician", 715, 315, [("Order Acceptance &amp; Loading Data", True), ("Launch &amp; Delivery Stage Updates", True),
                                    ("Drone Fault &amp; Dropped Parcel Reports", True), ("Dispatch Queue &amp; Pickup Offers", False)]),
    ("Firebase<br>(Auth &amp; Cloud Messaging)", 1060, 235, [("Firebase ID Token", False), ("Verified Identity", True),
                                                           ("Push Notifications", False)]),
    ("Cloudinary<br>(Image Storage)", 1325, 165, [("Signed Image Upload", False), ("Image URL", True)]),
    ("Weather Service<br>(Open-Meteo)", 1520, 175, [("Station Coordinates", False), ("Weather Forecast", True)]),
], 80, top=True)
ring([
    ("Smart Locker Controller<br>(Raspberry Pi 4)", 120, 320, [("Box, Lid &amp; Restart Commands", False), ("Heartbeats &amp; Door Events", True),
                                                               ("Command Results &amp; Control Logs", True), ("Bluetooth Public Key", False)]),
    ("Drone<br>(Raspberry Pi 5)", 470, 320, [("Drop &amp; Servo Test Commands", False), ("Signed Telemetry", True),
                                             ("Marker Detections &amp; Drop Events", True), ("Camera Video", True)]),
    ("Payment Gateway<br>(SePay VietQR)", 820, 195, [("VietQR Payment Request", False), ("Payment Confirmation", True)]),
    ("Email Service<br>(Gmail SMTP)", 1045, 165, [("OTP, PIN &amp; Order Emails", False)]),
    ("AI Engine<br>(Claude + Voyage AI)", 1240, 200, [("Question &amp; Retrieved Chunks", False), ("Embeddings &amp; Answer", True)]),
    ("Map Services<br>(OpenStreetMap, Nominatim, OSRM)", 1470, 225, [("Addresses &amp; Coordinates", False), ("Map Tiles, Locations &amp; Routes", True)]),
], CY + R + 280, top=False)

place_labels()

# final audit over every pair of lines
bad = sum(1 for i in range(len(lines)) for j in range(i + 1, len(lines)) if polylines_cross(lines[i][1], lines[j][1]))
print("crossings:", bad, "| labels:", len(labels))
assert bad == 0
print(d.save(OUT, scale=1.95))
