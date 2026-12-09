"""Physical ERD of every service database, from the real schema after all Flyway migrations.

Data: physical_schema.json, written by introspect.mjs (runs every migration in an in-memory PGlite and reads
pg_catalog back). Each table shows every column with its PostgreSQL type; key column:
  PK  primary key  ·  FK  foreign key constraint  ·  (FK)  id kept by the code only (same or other database)
  UQ  unique constraint.
Lines (crow's foot): solid = foreign key constraint, dashed = reference kept by the code. A reference to another
database goes to a grey dashed box of that table above the database frame. Audit columns (created_by,
actor_user_id, ...) are marked but not drawn, and each table draws a single line to another database (the most
specific one: box, order, mission, ticket, ... user), to keep the diagram readable.
Tables that are no longer part of the system are left out (wallet, old drone request flow, Bluetooth open test).

Run: python gen_erd.py [db ...]  ->  ../../drawio/erd_physical_NN-<db>.drawio (export the PNG with draw.io)"""
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, "..", ".."))
RP3 = os.path.normpath(os.path.join(ASSETS, "..", "..", "rp3", "srs-assets"))
sys.path.insert(0, os.path.join(RP3, "logical-erd-microservices", "_generator"))
import route as _route  # noqa: E402
from route import route_all, anchor  # noqa: E402  (A* router of Report 3, maze.py)

SCHEMA = json.load(open(os.path.join(HERE, "physical_schema.json"), encoding="utf-8"))
try:
    from PIL import ImageFont
    _F, _FB = ImageFont.truetype("arial.ttf", 12), ImageFont.truetype("arialbd.ttf", 12)
    tw = lambda s, b=False: (_FB if b else _F).getlength(s)
except Exception:  # pragma: no cover
    tw = lambda s, b=False: len(s) * 7.0

REMOVED = {"wallets", "wallet_transactions", "withdrawal_requests", "drone_delivery_requests", "ble_test_grants"}
HEAD, ROW, KEYW = 28, 20, 58
EXT_HEAD = 48

# database -> (file number, columns of tables, left to right)
DBS = {
    "user_db": ("01", [["user_profiles"], ["user_onboarding_state", "action_logs"]]),
    "auth_db": ("02", [["auth_accounts", "email_otps"], ["refresh_tokens", "social_identities", "system_settings",
                                                         "system_setting_audits"]]),
    "store_db": ("03", [["stores"], ["system_settings", "system_setting_audits"]]),
    "locker_db": ("04", [["repair_logs", "report_attachments", "locker_report_ratings"],
                         ["locker_reports", "locker_boxes"],
                         ["maintenance_schedules", "maintenance_inspection_logs", "maintenance_schedule_substitutions"],
                         ["drone_units", "drone_devices", "drone_iot_logs", "drone_maintenance_logs"],
                         ["lockers", "technician_presences"],
                         ["locker_installations", "locker_installation_checks", "locker_installation_photos"],
                         ["system_settings", "system_setting_audits"]]),
    "iot_db": ("05", [["gateway_devices", "device_statuses", "cabinet_hardware_configs"],
                      ["cabinet_control_logs", "box_hardware_status"],
                      ["box_access_logs", "access_attempts"],
                      ["ble_order_tokens", "ble_signing_keys"],
                      ["system_settings", "system_setting_audits"]]),
    "order_db": ("06", [["order_details", "order_status_history", "order_ratings", "order_complaints", "storage_handovers"],
                        ["orders"],
                        ["promotions", "promotion_claims", "promotion_usages"],
                        ["drone_missions", "drone_flight_track_points", "drone_flight_blocks"],
                        ["drone_pickups", "drone_pickup_offers", "drone_technician_presence"],
                        ["drone_parcel_incidents", "drone_incident_evidence", "drone_incident_timeline",
                         "drone_incident_resolution_proposals"],
                        ["drone_delivery_sessions", "drone_locker_comm_logs"],
                        ["drone_station_suspensions", "drone_station_suspension_logs", "system_settings",
                         "system_setting_audits"]]),
    "payment_db": ("07", [["user_bank_accounts", "system_settings", "system_setting_audits"], ["payments"], ["refunds"]]),
    "loyalty_db": ("08", [["loyalty_accounts", "point_transactions"], ["system_settings", "system_setting_audits"]]),
    "notification_db": ("09", [["notifications"], ["fcm_tokens"]]),
    "assistant_db": ("10", [["assistant_conversations", "assistant_messages", "eval_cases"],
                            ["kb_documents", "kb_chunks", "system_settings", "system_setting_audits"]]),
}
OWNER = {}                                  # table -> database that owns it (first one; settings tables are per db)
for db, v in SCHEMA.items():
    for t in v["tables"]:
        OWNER.setdefault(t, db)

USER = ("user_db", "user_profiles")
# id column -> referenced table (database, table); only bigint / integer columns, only when there is no FK constraint
REF = {
    "user_id": USER, "receiver_user_id": USER, "technician_id": USER, "assigned_technician_id": USER,
    "assigned_to_user_id": USER, "substitute_technician_id": USER, "original_technician_id": USER,
    "routed_to_user_id": USER, "resolved_by_user_id": USER, "actor_user_id": USER, "uploaded_by_user_id": USER,
    "admin_reviewer_id": USER, "changed_by_user_id": USER, "processed_by_user_id": USER, "updated_by_user_id": USER,
    "created_by_user_id": USER, "assigned_by_user_id": USER, "loaded_by_user_id": USER, "ended_by_user_id": USER,
    "deposited_by_user_id": USER, "reported_by_user_id": USER, "recovery_assigned_to_user_id": USER,
    "returned_to_hub_by_user_id": USER, "handed_over_by_user_id": USER, "suspended_by_user_id": USER,
    "proposed_by_user_id": USER, "parcel_returned_by_user_id": USER, "requester_user_id": USER, "receiver_id": USER,
    "staff_id": USER,
    "order_id": ("order_db", "orders"), "redelivery_order_id": ("order_db", "orders"),
    "locker_id": ("locker_db", "lockers"), "source_locker_id": ("locker_db", "lockers"),
    "destination_locker_id": ("locker_db", "lockers"), "recovery_locker_id": ("locker_db", "lockers"),
    "blocked_locker_id": ("locker_db", "lockers"), "reported_locker_id": ("locker_db", "lockers"),
    "box_id": ("locker_db", "locker_boxes"), "send_box_id": ("locker_db", "locker_boxes"),
    "receive_box_id": ("locker_db", "locker_boxes"), "reserved_box_id": ("locker_db", "locker_boxes"),
    "source_box_id": ("locker_db", "locker_boxes"), "storage_retrieval_box_id": ("locker_db", "locker_boxes"),
    "store_id": ("store_db", "stores"), "payment_id": ("payment_db", "payments"),
    "last_payment_id": ("payment_db", "payments"),
    "drone_unit_id": ("locker_db", "drone_units"), "drone_id": ("locker_db", "drone_units"),
    "mission_id": ("order_db", "drone_missions"), "pickup_id": ("order_db", "drone_pickups"),
    "report_id": ("locker_db", "locker_reports"), "schedule_id": ("locker_db", "maintenance_schedules"),
    "substitution_id": ("locker_db", "maintenance_schedule_substitutions"),
    "inspection_log_id": ("locker_db", "maintenance_inspection_logs"),
    "storage_retrieval_ticket_id": ("locker_db", "locker_reports"),
    "delivery_block_ticket_id": ("locker_db", "locker_reports"), "failure_ticket_id": ("locker_db", "locker_reports"),
    "pending_report_id": ("locker_db", "locker_reports"), "created_report_id": ("locker_db", "locker_reports"),
    "admin_created_report_id": ("locker_db", "locker_reports"), "escalated_report_id": ("locker_db", "locker_reports"),
    "inspection_report_id": ("locker_db", "locker_reports"),
    "account_id": ("auth_db", "auth_accounts"), "device_id": ("iot_db", "gateway_devices"),
}
# references that are drawn (the others are only marked (FK)): the owner / main link of each table
DRAWN = {"user_id", "order_id", "locker_id", "box_id", "send_box_id", "store_id", "payment_id", "drone_unit_id",
         "drone_id", "mission_id", "pickup_id", "report_id", "schedule_id", "substitution_id", "inspection_log_id",
         "storage_retrieval_ticket_id", "account_id", "device_id"}
# copies of a value that is reachable through another drawn line (marked (FK), not drawn)
NO_LINE = {("maintenance_inspection_logs", "locker_id"), ("maintenance_inspection_logs", "drone_unit_id"),
           ("drone_iot_logs", "order_id"),
           # order_db: reachable through the order or the mission
           ("order_ratings", "user_id"), ("order_complaints", "user_id"), ("promotion_usages", "user_id"),
           ("drone_flight_track_points", "order_id"), ("drone_delivery_sessions", "order_id"),
           ("drone_delivery_sessions", "drone_unit_id"), ("drone_parcel_incidents", "drone_unit_id"),
           ("drone_parcel_incidents", "order_id"), ("drone_locker_comm_logs", "locker_id"),
           ("promotions", "locker_id"), ("promotion_claims", "user_id"), ("drone_technician_presence", "user_id"),
           ("drone_station_suspension_logs", "locker_id")}
GAPS = {"locker_db": (170, 70), "order_db": (170, 70)}       # column gap, vertical gap
INT_TYPES = ("bigint", "integer", "bigserial", "serial", "smallint")


def short_type(t, default):
    t = (t.replace("character varying", "varchar").replace("timestamp without time zone", "timestamp")
         .replace("timestamp with time zone", "timestamptz").replace("double precision", "double")
         .replace("character(", "char(").replace("numeric", "decimal"))
    if default and default.startswith("nextval("):
        t = {"bigint": "bigserial", "integer": "serial"}.get(t, t)
    return t


class D:
    def __init__(self, name):
        self.name, self.cells, self.n = name, [], 0

    def nid(self):
        self.n += 1
        return f"e{self.n}"

    def v(self, value, x, y, w, h, style, parent="1"):
        cid = self.nid()
        self.cells.append(f'<mxCell id="{cid}" value="{html.escape(value, quote=True)}" style="{style}" vertex="1" '
                          f'parent="{parent}"><mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                          f'as="geometry"/></mxCell>')
        return cid

    def e(self, src, tgt, style, pts):
        cid = self.nid()
        p = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}"/>' for x, y in pts)
        arr = f'<Array as="points">{p}</Array>' if pts else ""
        self.cells.append(f'<mxCell id="{cid}" value="" style="{style}" edge="1" parent="1" source="{src}" '
                          f'target="{tgt}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')

    def save(self, path):
        xml = (f'<mxfile host="drawio"><diagram name="{self.name}" id="{self.name}"><mxGraphModel grid="0" '
               f'page="0" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               + "".join(self.cells) + "</root></mxGraphModel></diagram></mxfile>")
        open(path, "w", encoding="utf-8").write(xml)


TABLE = ("shape=table;startSize={head};container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;rowLines=0;"
         "fontStyle=1;align=center;resizeLast=1;html=1;whiteSpace=wrap;fontSize=12;fillColor={fill};"
         "swimlaneFillColor=#FFFFFF;strokeColor={stroke};fontFamily=Helvetica;fontColor=#000000;strokeWidth=1;"
         "columnLines=0;{extra}")
TROW = ("shape=tableRow;horizontal=0;startSize=0;swimlaneHead=0;swimlaneBody=0;fillColor=none;collapsible=0;"
        "dropTarget=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;strokeColor=inherit;top=0;left=0;right=0;"
        "bottom=0;fontSize=12;")
CELL = ("shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=0;overflow=hidden;"
        "fontSize=12;fontFamily=Helvetica;")
K_ST = CELL + "align=left;fontStyle=1;fontColor=#000000;spacingLeft=6;"
N_ST = CELL + "align=left;spacingLeft=6;fontColor=#000000;fontStyle={fs};"
T_ST = CELL + "align=right;fontColor=#555555;spacingRight=8;fontStyle=0;"
EDGE = ("edgeStyle=none;rounded=0;html=1;strokeColor=#000000;strokeWidth=1;endFill=0;startFill=0;endSize=10;"
        "startSize=10;")
LOGIC = "dashed=1;dashPattern=8 5;"


def table_rows(db, t):
    info = SCHEMA[db]["tables"][t]
    fkcols = {c: f for f in info["fks"] for c in f["cols"]}
    uq1 = {u["cols"][0] for u in info["uniques"] if len(u["cols"]) == 1}
    rows = []
    for c in info["columns"]:
        n = c["name"]
        keys = []
        if n in info["pk"]:
            keys.append("PK")
        if n in fkcols:
            keys.append("FK")
        elif n in REF and c["type"] in INT_TYPES and not (n in info["pk"] and len(info["pk"]) == 1 and n == "id"):
            keys.append("(FK)")
        elif t == "system_setting_audits" and n == "setting_key":
            keys.append("(FK)")
        if n in uq1 and "PK" not in keys:
            keys.append("UQ")
        rows.append((", ".join(keys), n, short_type(c["type"], c["default"])))
    return rows


def table_size(rows, title):
    nw = max(tw(n, False) for _, n, _ in rows) + 24
    tyw = max(tw(ty) for _, _, ty in rows) + 22
    kw = max([KEYW] + [tw(k, True) + 14 for k, _, _ in rows])
    w = max(kw + nw + tyw, tw(title, True) + 40, 200)
    return w, kw, nw, HEAD + ROW * len(rows) + 4


def draw_table(d, title, rows, x, y, sub=None, ext=False):
    w, kw, nw, h = table_size(rows, title)
    head = EXT_HEAD if ext else HEAD
    h = head + ROW * len(rows) + 4
    value = title if not sub else f'{title}<br><span style="font-weight:normal;font-style:italic;font-size:11px">({sub})</span>'
    tid = d.v(value, x, y, w, h, TABLE.format(head=head, fill="#F0F0F0" if ext else "#E6E6E6",
                                              stroke="#666666" if ext else "#333333",
                                              extra="dashed=1;dashPattern=6 4;" if ext else ""))
    for i, (k, n, ty) in enumerate(rows):
        r = d.v("", 0, head + i * ROW, w, ROW, TROW, parent=tid)
        d.v(k, 0, 0, kw, ROW, K_ST, parent=r)
        fs = 4 if "PK" in k else (2 if "FK" in k else 0)
        d.v(html.escape(n), kw, 0, w - kw - (w - kw - nw if False else 0) - (tw(ty) + 22), ROW, N_ST.format(fs=fs), parent=r)
        d.v(ty, w - (tw(ty) + 22), 0, tw(ty) + 22, ROW, T_ST, parent=r)
    return tid, (x, y, w, h)


def relations(db, tables):
    """(child, column, parent db, parent table, solid, many, mandatory)"""
    out, seen = [], set()
    for t in tables:
        info = SCHEMA[db]["tables"][t]
        cols = {c["name"]: c for c in info["columns"]}
        uq1 = {u["cols"][0] for u in info["uniques"] if len(u["cols"]) == 1} | ({info["pk"][0]} if len(info["pk"]) == 1 else set())
        for f in info["fks"]:
            c = f["cols"][0]
            if f["ref"] in tables:
                out.append((t, c, db, f["ref"], True, c not in uq1, cols[c]["notnull"]))
        fk = {c for f in info["fks"] for c in f["cols"]}
        prio = {"locker_boxes": 0, "orders": 1, "drone_missions": 2, "locker_reports": 3, "maintenance_schedules": 4,
                "drone_units": 5, "lockers": 6, "stores": 7, "payments": 8, "user_profiles": 9}
        for c in sorted(info["columns"], key=lambda c: (REF[c["name"]][0] != db, prio.get(REF[c["name"]][1], 10))
                        if c["name"] in REF else (2, 0)):
            n = c["name"]
            if n in fk or n not in REF or n not in DRAWN or c["type"] not in INT_TYPES or (t, n) in NO_LINE:
                continue
            pdb, pt = REF[n]
            if pdb == db and pt not in tables:
                continue
            if pt == t and pdb == db:
                continue
            key = (t, pdb, pt) if pdb == db else (t, "other-db")
            if key in seen:                       # one line per target inside the db, one line per table to other dbs
                continue
            seen.add(key)
            out.append((t, n, pdb, pt, False, n not in uq1, c["notnull"]))
        if t == "system_setting_audits" and "system_settings" in tables:
            out.append((t, "setting_key", db, "system_settings", False, True, True))
    return out


def gen(db):
    num, cols = DBS[db]
    tables = [t for col in cols for t in col]
    have = {t for t in SCHEMA[db]["tables"] if t not in REMOVED}
    assert set(tables) == have, (db, set(tables) ^ have)
    name = f"erd_physical_{num}-{db}"
    d = D(name)
    rels = relations(db, tables)
    ext = sorted({(pdb, pt) for _, _, pdb, pt, _, _, _ in rels if pdb != db})
    rows = {t: table_rows(db, t) for t in tables}
    size = {t: table_size(rows[t], t) for t in tables}
    (COLGAP, VGAP), MARGIN = GAPS.get(db, (110, 60)), 60
    n_ext_lines = sum(1 for r in rels if r[2] != db)
    ext_h = (EXT_HEAD + ROW + 4) if ext else 0
    y_frame = (40 + ext_h + 70 + 8 * n_ext_lines) if ext else 20
    t_top = y_frame + 70
    pos, x = {}, MARGIN + 20
    for col in cols:
        y = t_top
        cw = max(size[t][0] for t in col)
        for t in col:
            pos[t] = (x, y, size[t][0], size[t][3])
            y += size[t][3] + VGAP
        x += cw + COLGAP
    right = x - COLGAP + MARGIN + 20
    bottom = max(p[1] + p[3] for p in pos.values()) + 80
    frame = (20, y_frame, right - 20, bottom - y_frame)
    d.v("", *frame, "rounded=0;fillColor=#F9F9F9;strokeColor=#999999;strokeWidth=1;html=1;dashed=1;")
    d.v(db, 40, y_frame + 10, 300, 36, "text;html=1;align=left;verticalAlign=middle;fontSize=15;fontColor=#000000;"
                                       "fontFamily=Helvetica;fontStyle=1;")
    tid = {}
    for t in tables:
        tid[t], _ = draw_table(d, t, rows[t], pos[t][0], pos[t][1])
    # referenced tables of other databases: above the frame, near the tables that use them
    users = {}
    for c, col, pdb, pt, *_ in rels:
        if pdb != db:
            users.setdefault((pdb, pt), []).append(pos[c][0] + pos[c][2] / 2)
    eid, epos = {}, {}
    placed, xcur = [], 40
    for key in sorted(users, key=lambda k: sum(users[k]) / len(users[k])):
        pdb, pt = key
        prow = [("PK", "id", "bigint")]
        w = max(table_size(prow, pt)[0], tw(f"({pdb})") + 40, 210)
        want = sum(users[key]) / len(users[key]) - w / 2
        xx = max(xcur, want)
        placed.append([xx, key, w])
        xcur = xx + w + 50
    over = (placed[-1][0] + placed[-1][2]) - (right - 20) if placed else 0
    if over > 0:
        xmax = right - 20
        for p in reversed(placed):
            p[0] = min(p[0], xmax - p[2])
            xmax = p[0] - 50
    for xx, key, w in placed:
        pdb, pt = key
        i, (bx, by, bw, bh) = draw_table(d, pt, [("PK", "id", "bigint")], xx, 40, sub=pdb, ext=True)
        eid[key], epos[key] = i, (bx, by, bw, bh)
    # ---------------------------------------------------------------- routing
    boxes = {t: pos[t] for t in tables}
    boxes.update({("x",) + k: epos[k] for k in epos})
    boxes["_title"] = (36, y_frame + 8, tw(db, True) * 1.3 + 20, 40)
    ci = {t: i for i, col in enumerate(cols) for t in col}

    def row_y(t, col):
        idx = [r[1] for r in rows[t]].index(col)
        return pos[t][1] + HEAD + ROW * idx + ROW / 2
    edges = []
    for k, (c, col, pdb, pt, solid, many, mand) in enumerate(rels):
        yf = row_y(c, col)
        if pdb == db:
            colc = cols[ci[c]]
            tries = []
            if ci[c] == ci[pt] and abs(colc.index(c) - colc.index(pt)) == 1:
                down = pos[pt][1] > pos[c][1]
                tries.append(("B" if down else "T", "T" if down else "B", None, None))
            tries += [("LR", "LR", yf, None), ("LR", "LRTB", yf, None), ("LRTB", "LRTB", None, None)]
            edges.append({"key": k, "a": c, "b": pt, "tries": tries, "cross": False})
        else:
            b = ("x", pdb, pt)
            rl, rr = epos[(pdb, pt)][0], epos[(pdb, pt)][0] + epos[(pdb, pt)][2]
            face = "L" if rr < pos[c][0] else ("R" if rl > pos[c][0] + pos[c][2] else "LR")
            top_row = cols[ci[c]][0] == c
            edges.append({"key": k, "a": c, "b": b, "cross": True,
                          "tries": ([("T", "B", None, None), ("T", "LRB", None, None)] if top_row else [])
                          + [(face, "LRB", yf, None)]
                          + [("LR", "LRB", yf, None), ("LRTB", "LRTB", None, None)]})
    done = {}
    if edges:
        big = db in ("locker_db", "order_db")
        if db == "order_db":                      # very large canvas: coarser grid, larger search budget
            _route.CELL, _route.MAX_POPS = 8, 4_000_000
        for sp in ((1,) if big else (2, 1)):
            try:
                done = route_all(boxes, edges, walls=[frame], wall_doors=["T"], tag=db, pin_internal=True,
                                 polish=(1 if big else 4), attempts=int(os.environ.get("ERD_ATTEMPTS", 60 if sp == 1 else 25)), spacing=sp)
                break
            except RuntimeError:
                if sp == 1:
                    raise
    for e in edges:
        c, col, pdb, pt, solid, many, mand = rels[e["key"]]
        if e["key"] not in done:
            print("  MISSING", rels[e["key"]][:4])
            continue
        pts = done[e["key"]][0]
        start = "ERzeroToMany" if many else "ERzeroToOne"
        end = "ERmandOne" if mand else "ERzeroToOne"
        src = tid[c]
        dst = tid[pt] if pdb == db else eid[(pdb, pt)]
        st = EDGE + ("" if solid else LOGIC) + f"startArrow={start};endArrow={end};" \
            + anchor("exit", boxes[e["a"]], pts[0]) + anchor("entry", boxes[e["b"]], pts[-1])
        d.e(src, dst, st, pts[1:-1])
    out = os.path.join(ASSETS, "drawio", name + ".drawio")
    d.save(out)
    print(db, len(tables), "tables,", len(rels), "lines ->", out)


if __name__ == "__main__":
    for db in (sys.argv[1:] or list(DBS)):
        gen(db)
