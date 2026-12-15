"""Assemble Report5 Test Documentation: keep the template cover / styles, follow the school template sections
(I. Record of Changes; II. Testing Documentation: 1. Scope of Testing, 2. Test Strategy, 3. Test Plan,
4. Test Cases, 5. Test Reports) and the structure of the reference capstone reports."""
import datetime as dt
import json
import os
import re
import struct
import sys
import zipfile
from xml.sax.saxutils import escape as xesc

TEMPLATE, DATA, ASSETS, OUTPUT = sys.argv[1:5]
D = json.load(open(DATA, encoding="utf-8"))
UT_PATH = os.path.join(os.path.dirname(os.path.abspath(DATA)), "ut_results.json")
UT_ALL = json.load(open(UT_PATH, encoding="utf-8")) if os.path.exists(UT_PATH) else []
TW = 9050  # text width (dxa): A4 11906 - margins 1440 / 1416

body, media = [], []


def run(text, b=False, i=False, sz=None, color=None, font=None, shade=None):
    rp = ""
    if font:
        rp += f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
    if b:
        rp += "<w:b/><w:bCs/>"
    if i:
        rp += "<w:i/>"
    if color:
        rp += f'<w:color w:val="{color}"/>'
    if sz:
        rp += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    if shade:
        rp += f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>'
    return f'<w:r>{"<w:rPr>" + rp + "</w:rPr>" if rp else ""}<w:t xml:space="preserve">{xesc(text)}</w:t></w:r>'


def rich(text, **kw):
    """Render **bold** spans in bold and `command/code` spans in Consolas."""
    out = []
    base_sz = kw.get("sz")
    code_sz = min(base_sz - 1, 18) if base_sz else 19
    for part in re.split(r"(`[^`]+`|\*\*[^*]+\*\*)", text):
        if not part:
            continue
        if part.startswith("`"):
            ckw = {k: v for k, v in kw.items() if k not in ("font", "sz", "shade")}
            out.append(run(part[1:-1], font="Consolas", sz=code_sz, shade="F2F2F2", **ckw))
        elif part.startswith("**"):
            out.append(run(part[2:-2], b=True, **{k: v for k, v in kw.items() if k != "b"}))
        else:
            out.append(run(part, **kw))
    return "".join(out)


def para(content, style=None, jc=None, extra=""):
    pp = (f'<w:pStyle w:val="{style}"/>' if style else "") + extra + (f'<w:jc w:val="{jc}"/>' if jc else "")
    body.append(f'<w:p>{"<w:pPr>" + pp + "</w:pPr>" if pp else ""}{content}</w:p>')


def tc_field(text, flag, level):
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:instrText xml:space="preserve"> TC "{xesc(text)}" \\f {flag} \\l {level} </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r>')


def H(level, text, tc_f=False, tc_t=False, page_break_before=False):
    content = run(text)
    if tc_f:
        content += tc_field(text, "F", level)
    if tc_t:
        content += tc_field(text, "T", level)
    para(content, f"Heading{level}", extra="<w:pageBreakBefore/>" if page_break_before else "")


def P(text, **kw):
    para(rich(text, **kw), jc="both", extra='<w:spacing w:before="40" w:after="80" w:line="260" w:lineRule="auto"/>')


def bullet(text, level=0):
    ind = 360 + level * 360
    para(run("•\t") + rich(text), jc="both",
         extra=f'<w:tabs><w:tab w:val="left" w:pos="{ind}"/></w:tabs>'
               f'<w:spacing w:before="20" w:after="40" w:line="260" w:lineRule="auto"/>'
               f'<w:ind w:left="{ind}" w:hanging="300"/>')


def page_break():
    body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')


def toc(instr, placeholder):
    body.append('<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
                f'<w:r><w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
                f'<w:r><w:fldChar w:fldCharType="separate"/></w:r>{run(placeholder, i=True, color="808080")}'
                '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')


def figure(png, caption):
    data = open(os.path.join(ASSETS, png), "rb").read()
    pw, ph = struct.unpack(">II", data[16:24])
    scale = min(6.2 / (pw / 96), 7.8 / (ph / 96))
    cx, cy = int(pw / 96 * scale * 914400), int(ph / 96 * scale * 914400)
    k = len(media) + 1
    rid = f"rIdTd{k}"
    media.append((f"word/media/td_{k}.png", data, rid))
    pic = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
           f'<wp:docPr id="{2000 + k}" name="Figure {k}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks '
           f'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
           f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData '
           f'uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic '
           f'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{2000 + k}" '
           f'name="td_{k}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/><a:stretch>'
           f'<a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/>'
           f'</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:ln w="6350"><a:solidFill><a:srgbClr '
           f'val="BFBFBF"/></a:solidFill></a:ln></pic:spPr></pic:pic></a:graphicData></a:graphic>'
           f'</wp:inline></w:drawing></w:r>')
    para(pic, jc="center", extra='<w:keepNext/><w:spacing w:before="120" w:after="60"/>')
    para(run(caption), "FigureCaption")


def table(headers, rows, widths, caption=None, center_cols=(), merge_first=False, header_rows=None, roc_style=False):
    """Template table look: single borders, header fill FFE8E1, Calibri 10 (9pt compact for Record of Changes)."""
    assert abs(sum(widths) - TW) < 5, (sum(widths), headers)
    if caption:
        para(run(caption), "TableCaption", extra="<w:keepNext/>")
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    bcolor = "000000" if roc_style else "auto"
    out = [f'<w:tbl><w:tblPr><w:tblW w:w="{TW}" w:type="dxa"/><w:tblBorders>'
           + "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="{bcolor}"/>' for s in
                     ("top", "left", "bottom", "right", "insideH", "insideV"))
           + '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/>'
             '<w:right w:w="80" w:type="dxa"/></w:tblCellMar><w:tblLook w:val="04A0"/></w:tblPr>'
           + f"<w:tblGrid>{grid}</w:tblGrid>"]

    def cell(w, content, head=False, center=False, vmerge=None, span=1):
        shd = '<w:shd w:val="clear" w:color="auto" w:fill="FFE8E1"/>' if head else ""
        vm = "" if vmerge is None else ('<w:vMerge w:val="restart"/>' if vmerge == "restart" else "<w:vMerge/>")
        gs = f'<w:gridSpan w:val="{span}"/>' if span > 1 else ""
        lines = content.split("\n") if content else [""]
        jc = '<w:jc w:val="center"/>' if head or center else ""
        if roc_style:
            sp = '<w:spacing w:before="100" w:after="60" w:line="240" w:lineRule="auto"/>' if head else '<w:spacing w:before="60" w:after="60" w:line="240" w:lineRule="auto"/>'
            sz = 20 if head else 18
            color = "6E2500" if head else None
        else:
            sp = '<w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/>'
            sz = 20
            color = None
        ps = "".join(
            '<w:p><w:pPr>' + sp + jc + "</w:pPr>"
            + (rich(x, b=head, sz=sz, color=color, font="Calibri") if x else "") + "</w:p>" for x in lines)
        return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{gs}{vm}{shd}<w:vAlign w:val="center"/></w:tcPr>{ps}</w:tc>'

    for hr in (header_rows or [[(h, 1, None) for h in headers]]):
        cells, ci = [], 0
        for text, span, vm in hr:
            w = sum(widths[ci:ci + span])
            cells.append(cell(w, text, True, vmerge=vm, span=span))
            ci += span
        out.append('<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' + "".join(cells) + "</w:tr>")
    prev = None
    for r in rows:
        cs = []
        for k, (w, c) in enumerate(zip(widths, r)):
            vm = None
            if merge_first and k == 0:
                vm = "cont" if c == prev else "restart"
                c = "" if c == prev else c
            cs.append(cell(w, c, center=k in center_cols, vmerge=vm))
        prev = r[0] if merge_first else None
        out.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(cs) + "</w:tr>")
    out.append("</w:tbl>")
    body.append("".join(out))
    para("", extra='<w:spacing w:after="60"/>')


# ====================================================================== derived metrics
n_funcs = len(D["funcs"])
ut_total = sum(len(f["tests"]) for f in D["funcs"])
ut_passed = sum(1 for f in D["funcs"] for t in f["tests"] if t["res"] == "P")
ut_failed = sum(1 for f in D["funcs"] for t in f["tests"] if t["res"] == "F")
ut_untested = sum(1 for f in D["funcs"] for t in f["tests"] if t["res"] == "")
ut_n = sum(1 for f in D["funcs"] for t in f["tests"] if t["type"] == "N")
ut_a = sum(1 for f in D["funcs"] for t in f["tests"] if t["type"] == "A")
ut_b = sum(1 for f in D["funcs"] for t in f["tests"] if t["type"] == "B")
ut_cov = (ut_passed + ut_failed) * 100 / ut_total
ut_succ = ut_passed * 100 / ut_total

ci_total = len(UT_ALL)
ci_passed = sum(1 for r in UT_ALL if r["st"] == "P")
ci_failed = sum(1 for r in UT_ALL if r["st"] == "F")
ci_skipped = sum(1 for r in UT_ALL if r["st"] == "U")
ci_mods = len({r["svc"] for r in UT_ALL})

n_mods = len(D["modules"])
st_total = sum(len(m["cases"]) for m in D["modules"])

def round_stats(rk):
    tot = sum(len(m["cases"]) for m in D["modules"])
    ps = sum(1 for m in D["modules"] for c in m["cases"] if c[rk]["res"] == "Passed")
    fl = sum(1 for m in D["modules"] for c in m["cases"] if c[rk]["res"] == "Failed")
    pd = sum(1 for m in D["modules"] for c in m["cases"] if c[rk]["res"] == "Pending")
    na = sum(1 for m in D["modules"] for c in m["cases"] if c[rk]["res"] == "N/A")
    act = tot - na
    cov = (ps + fl) * 100 / act if act else 0.0
    suc = ps * 100 / act if act else 0.0
    mods = sum(1 for m in D["modules"] if any(c[rk]["res"] != "N/A" for c in m["cases"]))
    return dict(mods=mods, tot=tot, act=act, ps=ps, fl=fl, pd=pd, na=na, cov=cov, suc=suc)

R1_S = round_stats("r1")
R2_S = round_stats("r2")
R3_S = round_stats("r3")
st_passed, st_failed, st_pending, st_na = R3_S["ps"], R3_S["fl"], R3_S["pd"], R3_S["na"]
st_cov, st_succ = R3_S["cov"], R3_S["suc"]

failed_cases = [[c["id"], m["name"], c["desc"], c["note"] or "Defect logged for follow-up."]
                for m in D["modules"] for c in m["cases"] if c["res"] == "Failed"]
pending_cases = [[c["id"], m["name"], c["desc"], c["note"] or "Pending environmental / hardware prerequisite."]
                 for m in D["modules"] for c in m["cases"] if c["res"] == "Pending"]

dates = sorted(c["date"] for m in D["modules"] for c in m["cases"] if c["date"])


def fmt(oa):
    return (dt.date(1899, 12, 30) + dt.timedelta(days=oa)).strftime("%d/%m/%Y")


# ====================================================================== tables & data
SCOPE = [
    ("Authentication", "Sign Up", "Guest", "Ensure the guest can create a CUSTOMER account with valid information or by phone OTP, and the system shows an error for invalid inputs."),
    ("Authentication", "Sign In with Password", "All Roles", "Check that the user can sign in with email / phone and password and is taken to the home page of the account's role."),
    ("Authentication", "Sign In with Phone OTP or Google", "Guest, Customer", "Ensure the Firebase phone OTP and Google sign-in are verified on the server and wrong codes are rejected."),
    ("Authentication", "Sign In with Email OTP", "All Roles", "Ensure the 6-digit email OTP is accepted when correct and rejected when wrong or expired (300 s)."),
    ("Authentication", "Reset Password", "All Roles", "Test the password-reset flow: request the OTP by email, verify it and set a new password."),
    ("Authentication", "Admin Login with 2FA", "Admin", "Ensure the admin needs the password and the email OTP, and the session is closed after 5 wrong OTPs."),
    ("Authentication", "Log in to Kiosk by OTP", "Customer", "Ensure a walk-in customer signs in at the kiosk with a phone or email one-time code, and wrong inputs or codes are refused."),
    ("Profile Management", "Update Profile", "All Roles", "Ensure all users can update their personal information and avatar."),
    ("Profile Management", "Change Password", "All Roles", "Verify a registered user can change the password and the other sessions are revoked."),
    ("Profile Management", "Delete Account", "Customer", "Ensure the account is deleted, its email / phone are released and it can no longer sign in."),
    ("Store & Locker Search", "Search Stores and Lockers", "Guest, Customer", "Ensure users can search stores and lockers on the list and the map with online status and free boxes."),
    ("Store & Locker Search", "View Locker Box Map", "Customer", "Check that the real box layout shows the state of every box and only free boxes can be booked."),
    ("Locker Send", "Send Parcel", "Customer", "Ensure the customer can create a SEND order with receiver, voucher and points, and the box is held until payment."),
    ("Locker Send", "Drop Parcel and Share Pickup Code", "Customer", "Ensure the sender can open the paid box, confirm the drop and share the pickup code; the receiver receives the code."),
    ("Locker Send", "Change Pickup PIN", "Customer", "Ensure the owner can regenerate the PIN of a stored order and the old PIN stops working at once."),
    ("Locker Send", "Pick Up Parcel at Kiosk", "Receiver", "Ensure the receiver opens the box with the PIN or QR; after 5 wrong codes the kiosk checks codes slowly for 15 minutes but the correct code still opens the box."),
    ("Locker Rental", "Rent Locker", "Customer", "Ensure the customer can rent a box by the hour, pay and reopen it with the rental PIN."),
    ("Locker Rental", "Extend and End Rental", "Customer", "Ensure the customer can extend a rental (only the difference is charged) and end it."),
    ("Locker Rental", "Pay Overdue Fee", "Customer, Receiver", "Ensure the box opens only after the overtime fee is paid and overdue orders expire after 72 hours."),
    ("Payment", "Pay by VietQR (SePay)", "Customer", "Ensure the order becomes PAID only when the SePay webhook confirms the full amount, and duplicated webhooks are ignored."),
    ("Payment", "Pay with Loyalty Points", "Customer", "Ensure point redemption follows the limits (at least 1,000 points, at most 50 % of the order) and the rest is paid by VietQR."),
    ("Payment", "Request Refund", "Customer", "Ensure the customer can request a refund within 7 days with a reason and follow its status."),
    ("Order Management", "View My Orders and Incoming Orders", "Customer, Receiver", "Ensure the customer and the receiver see only their own orders with status history and payments."),
    ("Order Management", "Rate Order and Send Complaint", "Customer", "Ensure the customer can rate a completed order once or send a complaint and receive the admin reply."),
    ("Promotion & Loyalty", "Save and Apply Vouchers", "Customer", "Ensure vouchers can be saved, applied with their scope and minimum amount, and exchanged for points."),
    ("Promotion & Loyalty", "Earn Loyalty Points", "Customer", "Ensure completed orders earn 10 % as points, tiers follow lifetime points and points are reversed on refund."),
    ("Incident Report", "Report Locker Incident", "Customer", "Ensure the customer can report a faulty box with title and photos and the box becomes PENDING_CHECK."),
    ("Drone Delivery", "Book Drone Delivery", "Customer", "Ensure booking checks the receiver locker, weight (<= 5,000 g), distance (<= 5 km), weather and calculates the fee by weight."),
    ("Drone Delivery", "Track Drone Delivery", "Customer, Receiver", "Ensure the customer sees every stage, the live position and can cancel only while awaiting dispatch."),
    ("Drone Delivery", "Drone Home Pickup", "Customer, Drone Technician", "Ensure the pickup is offered to the nearest technician on duty and fails with a refund when not served in time."),
    ("Drone Operation", "Dispatch and Confirm Loading", "Drone Technician", "Ensure the technician accepts an order with an idle drone (battery >= 20 %) and confirms weight, seal code and checklist."),
    ("Drone Operation", "Launch and Report Flight Failure", "Drone Technician", "Ensure launch respects flight hours and suspensions, and a failed flight puts the order in refund."),
    ("Drone Operation", "Handle Pickup Exceptions", "Drone Technician, Customer", "Ensure a heavier parcel needs a paid surcharge, and a failed pickup or a cancellation before flight refunds the sender and records the parcel return."),
    ("Drone Operation", "Manage Drone Fleet", "Drone Technician", "Ensure the technician can claim drones, change status with reason and update battery and maintenance notes."),
    ("Maintenance", "Manage Shift", "Locker Technician, Drone Technician", "Ensure only technicians on shift with location on receive tickets, offers and missions."),
    ("Maintenance", "Handle Incident Ticket", "Locker Technician", "Ensure the technician can claim, extend the SLA (max 2 x 24 h), return and resolve tickets with photos."),
    ("Maintenance", "Perform Periodic Inspection", "Locker Technician, Drone Technician", "Ensure the device's technician inspects it, passing all items advances the due date and a failed item opens a ticket automatically."),
    ("Maintenance", "Acknowledge Inspection and Substitute Technician", "Admin", "Ensure the admin confirms each recorded inspection criterion and can give only an overdue period to another technician once."),
    ("Maintenance", "Handle Drone Incident Ticket", "Drone Technician, Admin", "Ensure an admin drone report goes to the drone's technician, who accepts, logs, extends the SLA (max 2 times) and resolves it."),
    ("Maintenance", "Emergency Open and IoT Devices", "Locker Technician", "Ensure the technician can open boxes, control the lid and restart controllers only of assigned lockers."),
    ("Administration", "View Dashboard and Revenue Report", "Admin", "Check that the dashboard and the revenue report use the money actually collected and refunds are deducted."),
    ("Administration", "Manage Accounts", "Admin", "Ensure the admin can search users, create staff, lock / unlock and delete accounts."),
    ("Administration", "Manage Stores, Lockers and Boxes", "Admin", "Test CRUD of stores, lockers and boxes, batch creation and that occupied boxes cannot be deleted."),
    ("Administration", "Manage Drones and Drop Incidents", "Admin", "Ensure the admin can register drones and decide free redelivery or compensation for dropped parcels."),
    ("Administration", "Process Refunds", "Admin", "Ensure the admin approves with a transfer receipt or rejects with a reason."),
    ("Administration", "Manage Promotions and Loyalty Rules", "Admin", "Ensure the admin can create promotions with period, usage limit, locker scope and point price."),
    ("Administration", "Configure Business Settings and Jobs", "Admin", "Ensure business rules can be changed without restart, are audited, and scheduled jobs can be run on demand."),
    ("Notification", "Receive Notifications", "All Roles", "Ensure push, email, SMS and in-app notifications are delivered in Vietnamese or English (matching the account language) and only the owner can read or delete them."),
    ("AI Assistant", "Ask AI Assistant", "All Roles", "Ensure answers cite only documents the role may read, the asker's own orders and live business settings, and off-topic questions are refused."),
    ("AI Assistant", "Manage Knowledge Base", "Admin", "Ensure uploaded documents are indexed with their allowed roles and the retrieval evaluation can be run."),
    ("IoT Locker", "Open Box via Bluetooth", "Customer", "Ensure only granted accounts get a one-time signed token valid for 120 s to open a box over Bluetooth."),
    ("IoT Locker", "Execute Cabinet Command", "Locker Controller", "Ensure the Pi executes open / lid / restart commands over MQTT and reports heartbeats, door states and results."),
    ("Locker Installation", "Manage Locker Installation", "Admin", "Ensure the admin can create the installation record only for a locker without held boxes and without another open record, and that approving makes the locker ACTIVE while returning or cancelling keeps it hidden from customers."),
    ("Locker Installation", "Install and Commission Locker", "Locker Technician", "Ensure only the assigned technician can work on the record, the controller is paired by the kiosk QR, automatic steps are confirmed from cabinet data, manual steps need photos and submitting needs every step and 2 site photos."),
    ("Maintenance", "Door Left Open Alert and Ticket", "Customer, Locker Technician, Admin", "Ensure the kiosk reminds the customer to close the door, a door left open past the configured time opens one DOOR_LEFT_OPEN ticket for the locker technician, an empty box is held and the ticket is completed only with the door closed."),
    ("Drone Operation", "Confirm Drone Return to Station", "Drone Technician, Admin", "Ensure the drone stays RETURNING after the parcel is in the box until the launching technician (pre-filled Pixhawk battery) or the admin confirms the return, and a drone not back in time becomes FAULT."),
    ("Locker Send", "Protect the Pickup Code of a Send Order", "Customer, Receiver", "Ensure a send order to the sender's own account is refused and, after drop-off, only the receiver gets the pickup code and can open the box."),
    ("Administration", "View Process Guides", "All Roles", "Ensure each role sees the step-by-step process diagrams of its role and can open the screens and guides from a step."),
    ("Locker Send", "Kiosk Send Order and XL Suitcase Box", "Customer", "Ensure walk-in customers create send orders at the kiosk (pickup code hidden from sender) and mobile customers send parcels in XL suitcase boxes with separate XL send and overtime fees."),
    ("Locker Rental", "Overdue Parcel Storage and Counter Handover", "Locker Technician, Admin", "Ensure technicians retrieve expired parcels by OTP into storage, counter staff confirm receipt and hand over items with 4-digit phone check and photo, and returned dropped parcels appear in Storage."),
    ("Drone Delivery", "Home Pickup Checklist, Weighing and Camera", "Drone Technician, Customer, Admin", "Ensure home pickup records weight, scale photo and sender signature, station weight variance > 50 g blocks launch until admin approval, live camera uses signed Cloudflare Tunnel links and own booked boxes are not falsely flagged."),
    ("IoT Locker", "Cabinet Wi-Fi, Remote Kiosk and Realtime Sync", "Admin, Customer", "Ensure admin configures RSA-encrypted cabinet Wi-Fi with fallback, controls kiosk modes, views read-only remote kiosk screen and clients resync missed events on reconnect."),
    ("Maintenance", "Drone Maintenance Lifecycle and Audit", "Drone Technician, Locker Technician, Admin", "Ensure drone periodic schedules set MAINTENANCE only on inspection start and return to IDLE only on admin PASS acknowledgement, lockers require a technician, Simulation & Demo flags toggle cleanly and actions are audited."),
]

STAGES = [
    ("Unit Testing", "Developers (all 4 members)",
     "After each service / controller implementation; re-run automatically on every PR and release build (`mvn -B test`).",
     "Isolated service methods, domain rules, state transitions, validation and error handling with mocked repositories.",
     "- All unit tests pass in CI (0 failures).\n- Core backend functions cover Normal, Abnormal and Boundary cases (>= 95% executed)."),
    ("Integration Testing", "Back-end & IoT developers",
     "Iterations 1–4; triggered after integrating services, databases, brokers and the Pi controller.",
     "Cross-service REST calls, PostgreSQL persistence, RabbitMQ events, MQTT commands and SePay webhook idempotency.",
     "- Integrated workflows exchange valid payloads and persist consistent state.\n- Duplicate webhooks and unauthorized calls are rejected safely."),
    ("System Testing", "All team members (led by Test Leader)",
     "Round 1 (28/09–08/11/2026), Round 2 (11/11–07/12/2026: F3-G12, WF-04 28/11, Regression 06–07/12), Round 3 (08/12–13/12/2026: F3-G21 fixes & Meeting 16 flows).",
     "End-to-end business workflows WF-01 to WF-04 across Mobile App, Kiosk, Admin Web, Back-end and Cabinet CAB-TU01.",
     "- All planned modules are executed (>= 95% coverage).\n- Core business flows pass without blocking defects; remaining findings are documented."),
    ("Acceptance Testing (UAT)", "Team & Supervisor review",
     "Final pre-release verification in Round 3 (08/12–13/12/2026) on production with demo accounts and CAB-TU01.",
     "Complete real-world user journeys (home pickup drone delivery, box rental/send, incident resolution, periodic & installation maintenance).",
     "- All four main workflows demonstrate end-to-end readiness.\n- Known limitations and hardware/external constraints are clearly reported."),
]

TYPES = [
    ("Unit Testing",
     "Verify and validate each individual code unit (service methods, controllers, event listeners) in isolation.",
     "White-box testing using JUnit 5, Mockito, AssertJ, MockMvc and `flutter_test` (Normal / Abnormal / Boundary partitioning).",
     "- Zero failed unit tests in CI on every PR.\n- Representative business functions achieve >= 95% execution coverage."),
    ("Interface & API Testing",
     "Check request/response schemas, HTTP status codes, validation errors, API gateway routing and MQTT / STOMP contracts.",
     "Contract and schema verification via Swagger UI (OpenAPI), Postman and MockMvc.",
     "- All endpoints return expected status codes, error keys and payload fields."),
    ("Integration Testing",
     "Verify correct interaction among microservices, PostgreSQL databases, RabbitMQ events, MQTT broker and SePay webhooks.",
     "Service-to-database and broker integration scenarios (including Testcontainers PostgreSQL suites).",
     "- Data remains consistent across services and idempotent on webhook / MQTT retries."),
    ("System / End-to-End Testing",
     "Validate complete business workflows WF-01 to WF-04 across Mobile App, Kiosk, Admin Web, Back-end and Cabinet.",
     "Black-box scenario testing (Equivalence Partitioning, Boundary Value Analysis, Error Guessing) on production across 3 rounds.",
     "- All 62 modules (408 TCs) executed by Round 3; >= 90% pass rate with open findings logged and tracked."),
    ("UI & Usability Testing",
     "Verify screen layout, navigation, Vietnamese/English validation messages and responsive rendering across phone, 1024x600 kiosk and desktop/mobile admin web.",
     "Manual UI checklist inspection and cross-screen verification on Android devices, Chromium kiosk and Chrome.",
     "- Screens render without overflow; user feedback and error states are clear."),
    ("Security & Access Control Testing",
     "Verify authentication, Admin 2FA, role-based access control (RBAC), resource ownership, BLE signed tokens and pickup PIN lockout.",
     "Negative access attempts across roles, expired OTP / token tests and brute-force lockout checks.",
     "- Unauthorized requests are blocked (401/403); sensitive actions require valid ownership and 2FA/OTP."),
    ("Regression Testing",
     "Ensure bug fixes and recent feature updates (OTP kiosk login, direct PIN sharing, F3-G12, WF-03/WF-04, F3-G21, Meeting 16 updates) do not break existing flows.",
     "Re-execution of core end-to-end workflows in Round 2 (11/11–07/12/2026) and Round 3 (08/12–13/12/2026) on production.",
     "- All regression modules re-executed across Rounds 2–3; F3-G21 defects verified fixed and remaining gaps documented."),
    ("Hardware Testing",
     "Verify that the Raspberry Pi 5 controller drives lock relays, reads door sensors and operates the roof sliding lid on cabinet CAB-TU01.",
     "Bench and live hardware verification using `debug_gpio.py` and the controller `/service` panel over MQTT.",
     "- Every box opens reliably on command; physical sensor wiring gaps are documented."),
]

LEVELS = [
    ("Unit Testing", "X", "", "", ""),
    ("Interface & API Testing", "X", "X", "", ""),
    ("Integration Testing", "", "X", "", ""),
    ("System / End-to-End Testing", "", "", "X", "X"),
    ("UI & Usability Testing", "", "", "X", "X"),
    ("Security & Access Control Testing", "X", "X", "X", ""),
    ("Regression Testing", "", "X", "X", "X"),
    ("Hardware Testing", "", "X", "X", ""),
]

TOOLS = [
    ("Unit Testing (Back-end)", "JUnit 5, Mockito, AssertJ", "Open Source", "JUnit 5.12.2, Mockito 5.17.0, AssertJ 3.27.7"),
    ("Integration Testing (Database)", "Testcontainers (PostgreSQL)", "Open Source", "1.21.4"),
    ("Build & CI Runner", "Apache Maven, GitHub Actions", "Apache / GitHub", "Maven 3.9.10"),
    ("API Testing & Docs", "Postman, Swagger UI (springdoc)", "Postman / Open Source", "Latest stable"),
    ("Mobile App Testing", "`flutter_test`, Android Studio", "Google (Open Source)", "Flutter 3.44.9"),
    ("Web UI Inspection", "Chrome DevTools", "Google", "Latest stable"),
    ("Cabinet Hardware Testing", "Pi Service Panel (`/service`), `debug_gpio.py`", "In-house", "1.0"),
    ("Defect & Issue Tracking", "GitHub Issues, Report3 Project Tracking", "GitHub / Microsoft", "Excel (.xlsx)"),
]

HR = [
    ("Nguyễn Quốc Bảo Huy", "Test Leader", "Plan testing strategy and schedule, assign test modules to members, review test cases, execute unit/regression tests and approve test reports."),
    ("Trương Nguyễn Thái Bình", "Member", "Write and execute integration/system test cases for accounts, locker send/rental, payment and admin web; compile the Excel test reports and statistics."),
    ("Lê Thị Yến Vi", "Member (Project Leader)", "Write and execute test cases for drone delivery, home pickup and drone fleet operations; write backend unit tests and verify defect fixes."),
    ("Trần Kim Nhã", "Member", "Write and execute test cases for locker/drone technicians, kiosk UI, Bluetooth open, locker installation (F3-G12) and Raspberry Pi cabinet hardware."),
]

ENV = [
    ("Back-end Server", "Azure Virtual Machine + Docker Compose", "Microsoft Azure", "Ubuntu 24.04"),
    ("Database", "PostgreSQL, pgvector (132 Flyway migrations)", "PostgreSQL Global Development Group", "16"),
    ("Message Broker", "RabbitMQ, Eclipse Mosquitto (MQTT)", "Broadcom, Eclipse Foundation", "RabbitMQ 3, Mosquitto 2"),
    ("Admin Web Testing", "Google Chrome (admin.locker-drone.tech)", "Google", "Latest stable"),
    ("Mobile App Testing", "Android smartphones (BLE, GPS, Camera)", "Google", "Android 11–15"),
    ("Locker Cabinet & Kiosk", "Raspberry Pi 5 + 7-inch touch screen (CAB-TU01)", "Raspberry Pi Ltd", "Raspberry Pi OS (64-bit)"),
    ("Unit Test Execution", "Windows 11 PC, Temurin / Oracle JDK", "Microsoft, Oracle", "Windows 11, JDK 21"),
]

MILESTONES = [
    ("Test Plan & Strategy Definition", "28/09/2026", "02/10/2026"),
    ("Backend Unit Test Development & CI Runs", "13/09/2026", "14/12/2026"),
    ("System & Hardware Execution — Round 1 (Modules 1–46)", "28/09/2026", "08/11/2026"),
    ("Post-Review 2, F3-G12 (11/11), WF-04 (28/11) & Regression — Round 2 (Modules 1–53)", "11/11/2026", "07/12/2026"),
    ("Fix Verification (F3-G21, F2-G15) & Meeting 16 Flows — Round 3 (Modules 1–62)", "08/12/2026", "13/12/2026"),
    ("Final Test Report & Documentation Compilation", "13/12/2026", "14/12/2026"),
]

# ====================================================================== body
para(run("Table of Contents"), "TOCHeading")
toc('TOC \\o "1-3" \\h \\z \\u', "Table of contents - right-click and choose Update Field.")
para(run("List of Figures"), "TOCHeading", extra="<w:pageBreakBefore/>")
toc('TOC \\h \\z \\f F \\t "FigureCaption,3"', "List of figures.")
para(run("List of Tables"), "TOCHeading", extra="<w:pageBreakBefore/>")
toc('TOC \\h \\z \\f T \\t "TableCaption,3"', "List of tables.")

H(1, "I. Record of Changes", page_break_before=True)
roc = [["", "", "", ""] for _ in range(4)]
table(["Date", "A*\nM, D", "In charge", "Change Description"], roc, [1115, 735, 1270, 5930], center_cols=(0, 1), roc_style=True)
para(run("*A - Added M - Modified D - Deleted", sz=18), jc="both")

# ---------------------------------------------------------------------- II.1
H(1, "II. Testing Documentation", tc_f=True, tc_t=True, page_break_before=True)
H(2, "1. Scope of Testing", tc_t=True)
P("This document defines the testing scope, strategy, test plan, test case workbooks and execution results for the "
  "**Lock.R – Smart Locker System with Drone Delivery**. Testing validates that implemented features satisfy the "
  "functional and non-functional requirements across the Flutter mobile application (Customer, Locker Technician, Drone "
  "Technician), the React admin web portal (admin.locker-drone.tech), the cabinet kiosk UI, the Raspberry Pi cabinet "
  "controller (CAB-TU01), and the Spring Boot microservices (api.locker-drone.tech).")

H(3, "1.1 In-Scope Features and Functions")
P(f"Functional testing covers **{len(SCOPE)} core functions** across 17 feature groups, spanning all user roles and "
  "hardware/IoT interactions:")
table(["Feature", "Function", "Role", "Description"], [list(r) for r in SCOPE], [1700, 2100, 1550, 3700],
      "Table 1.1: Functional Scope of Testing", merge_first=True)
P("In addition to functional behavior, testing covers the following **non-functional aspects**:")
bullet("**User Interface & Usability:** Layout consistency, responsive rendering on Android smartphones, 1024×600 cabinet "
       "touch-screen kiosks and desktop/mobile admin web views, plus Vietnamese/English validation messages.")
bullet("**Security & Access Control:** JWT authentication, Admin two-factor authentication (2FA), role-based access "
       "control (RBAC), resource ownership checks, signed one-time BLE open tokens (120 s TTL) and pickup PIN lockout "
       "after 5 failed attempts.")
bullet("**API Contract & Synchronization:** Consistent state transitions across REST APIs, PostgreSQL databases, "
       "RabbitMQ domain events, MQTT cabinet/drone topics and idempotent SePay VietQR payment webhooks.")

H(3, "1.2 Out of Scope")
P("The following areas are excluded from Lock.R project testing:")
bullet("Internal availability, banking core processing and SLA guarantees of third-party external providers (SePay bank "
       "infrastructure, Firebase Auth/FCM, Resend email delivery, Cloudinary media CDN, Anthropic Claude, Voyage AI, "
       "OpenStreetMap/OSRM and Open-Meteo).")
bullet("Civil aviation regulatory certification and autonomous outdoor beyond-visual-line-of-sight (BVLOS) flight "
       "certification; live drone missions in production testing use the built-in drone simulator alongside bench/tethered "
       "hardware checks.")
bullet("High-concurrency stress, load and penetration testing beyond functional system verification capacity.")
bullet("Mobile devices running Android versions older than Android 7.0 (API 24), iOS builds, or legacy web browsers "
       "outside Google Chrome and Microsoft Edge.")

H(3, "1.3 Testing Stages and Acceptance Criteria")
P("Testing is organized into four progressive stages from isolated code units to full system acceptance:")
table(["Stage / Level", "In Charge", "Inputs & Timing", "Key Focuses", "Acceptance Criteria"],
      [list(r) for r in STAGES], [1350, 1550, 1850, 2150, 2150],
      "Table 1.2: Testing Stages and Acceptance Criteria")

H(3, "1.4 Assumptions and Constraints")
bullet("A dedicated deployed environment (api.locker-drone.tech on Azure VM, admin.locker-drone.tech on Cloudflare) "
       "with PostgreSQL 16 schemas initialized by 132 Flyway migrations is available throughout testing.")
bullet("Demo and role-specific test accounts (CUSTOMER, LOCKER_TECHNICIAN, DRONE_TECHNICIAN, ADMIN) and seeded "
       "store, locker, box and drone records are prepared before each execution round.")
bullet("Physical hardware testing relies on cabinet CAB-TU01 (7 boxes + sliding roof lid); when physical hardware or a "
       "second cabinet is unavailable, `simulate_demo_cabinet.py` simulates cabinet MQTT responses.")
bullet("PostgreSQL Testcontainers integration suites (`*PostgresTest`, including F038 `DroneOrderBookingService`) require "
       "a running Docker daemon on the local test runner; in the final execution round (10/12/2026), all Docker-backed "
       "PostgreSQL suites were executed against Docker Desktop 28.5.1 with JDK 21 and passed with zero failures.")
bullet("SMS OTP delivery on trial accounts is restricted to verified phone numbers, and real email OTP steps require an "
       "accessible inbox rather than non-routable demo addresses.")

# ---------------------------------------------------------------------- II.2
H(2, "2. Test Strategy", tc_t=True)
P("The Lock.R test strategy combines automated unit testing in continuous integration with structured manual and "
  "hardware-in-the-loop system testing on the deployed production stack. The testing lifecycle follows seven steps: "
  "(1) review SRS/design specifications and identify test scope; (2) design unit test matrices and end-to-end test "
  "scenarios; (3) prepare test accounts, seed data and hardware/simulator setup; (4) execute automated unit tests and "
  "manual integration/system rounds; (5) log and track defects in GitHub Issues and Report3_Project Tracking_LockR.xlsx; "
  "(6) verify fixes and run regression rounds; and (7) compile test statistics and final acceptance evidence.")

H(3, "2.1 Testing Types")
table(["Testing Type", "Objective", "Technique", "Completion Criteria"], [list(r) for r in TYPES],
      [1750, 2500, 2400, 2400], "Table 2.1: Testing Types")

H(3, "2.2 Test Levels")
P("Table 2.2 maps each testing type to the four test levels executed in the project (Unit, Integration, System, Acceptance):")
w5 = [2650, 1600, 1600, 1600, 1600]
table(None, [list(r) for r in LEVELS], w5, "Table 2.2: Test Levels", center_cols=(1, 2, 3, 4),
      header_rows=[[("Type of Tests", 1, "restart"), ("Test Level", 4, None)],
                   [("", 1, "cont"), ("Unit", 1, None), ("Integration", 1, None), ("System", 1, None), ("Acceptance", 1, None)]])

H(3, "2.3 Supporting Tools")
P("The following tools support test execution, API verification, hardware diagnostics and defect tracking:")
table(["Purpose", "Tool", "Vendor / In-house", "Version"], [list(r) for r in TOOLS], [2100, 2700, 2000, 2250],
      "Table 2.3: Supporting Tools")

# ---------------------------------------------------------------------- II.3
H(2, "3. Test Plan", tc_t=True)
H(3, "3.1 Human Resources")
table(["Worker / Doer", "Role", "Specific Responsibilities / Comments"], [list(r) for r in HR], [2300, 1300, 5450],
      "Table 3.1: Human Resources", center_cols=(1,))

H(3, "3.2 Test Environment")
table(["Purpose", "Tool", "Provider", "Version"], [list(r) for r in ENV], [2100, 2950, 2100, 1900],
      "Table 3.2: Test Environment")

H(3, "3.3 Test Milestones")
table(["Milestone Task", "Start Date", "End Date"], [list(r) for r in MILESTONES], [4450, 2300, 2300],
      "Table 3.3: Test Milestones", center_cols=(1, 2))

# ---------------------------------------------------------------------- II.4
H(2, "4. Test Cases", tc_t=True)
P("Detailed test specifications and execution logs are maintained in two Microsoft Excel workbooks accompanying this "
  "report:")
bullet(f"**Unit Test Cases** (Report5_Unit Test_LockR.xls): Documents **{n_funcs} representative backend functions** "
       f"(F001–F{n_funcs:03d}) totaling **{ut_total} unit test cases** structured with Precondition, Input, Return, Exception and "
       "Log Message matrices, classified into Normal (N), Abnormal (A) and Boundary (B) cases. Execution results are "
       f"collected directly from Surefire XML reports of the full backend `mvn -B test` run ({ci_total:,} tests across "
       f"{ci_mods} backend modules).")
bullet(f"**Integration, System & Acceptance Test Cases** (Report5_Test Report_LockR.xlsx): Documents **{n_mods} feature "
       f"and regression modules** totaling **{st_total} test cases**, each recording Test Case ID, Description, Procedure, "
       "Expected Results, Pre-conditions, Execution Status (Passed / Failed / Pending / N/A), Test Date, Tester "
       "and Defect/Observation Notes.")

WORKBOOK_SUMMARY = [
    ("Unit Test Workbook", "Report5_Unit Test_LockR.xls",
     f"Cover, Functions, Statistics, F001–F{n_funcs:03d}",
     f"{n_funcs} functions / {ut_total} UTCs (backed by {ci_total:,} CI JUnit tests)",
     "Auth, User, Store, Order, Payment, Loyalty, Notification, Locker, IoT, Assistant, Commissioning, Wi-Fi & Live Data"),
    ("System & Integration Test Workbook", "Report5_Test Report_LockR.xlsx",
     "Cover, Test Cases, Test Statistics, 62 Module Sheets (Rounds 1–3)",
     f"{n_mods} modules / {st_total} TCs (3 rounds)",
     "Authentication, Locker Send/Rental & XL Box, Storage Handover, VietQR, Drone Delivery/Checklist/Camera, Maintenance & Audit, Admin Web, AI Assistant, BLE/IoT/Wi-Fi, Installation & Regression"),
]
table(["Workbook", "File Name", "Sheets Included", "Total Scope", "Covered Areas"],
      WORKBOOK_SUMMARY, [1550, 1950, 1750, 1650, 2150], "Table 4.1: Summary of Test Case Workbooks")

# ---------------------------------------------------------------------- II.5
H(2, "5. Test Reports", tc_f=True, tc_t=True)
P("This section summarizes the latest test execution results as of **14/12/2026** (aligned with team meeting minutes 01–16 "
  "in Bien_ban_hop_nhom_LockR_v2.docx), extracted from Report5_Unit Test_LockR.xls and Report5_Test Report_LockR.xlsx.")

H(3, "5.1 Unit Test Report")
P(f"In the latest backend `mvn -B test` run on branch `main` (commit `b9e73194`, 14/12/2026), "
  f"**{ci_total:,} automated tests** were collected across {ci_mods} backend modules (**{ci_passed:,} passed**, **{ci_failed} failed**, "
  f"**{ci_skipped} skipped**: 78 PostgreSQL Testcontainers suites skipped because Docker was unavailable in this run, plus 6 intentionally disabled QA audit tests). "
  f"Across all **{n_funcs} documented matrix functions** (F001–F{n_funcs:03d}, **{ut_total} UTCs**, including F3-G31, F3-G30, F2-G18, F1-G24/26/27, F4-G13, F3-G32): "
  f"**{ut_passed} Passed**, **{ut_failed} Failed** and **{ut_untested} Untested**, achieving **{ut_cov:.2f}% test coverage** "
  f"and **{ut_succ:.2f}% test successful coverage**.")
UT_SUMMARY = [
    ("Normal (N)", str(ut_n), f"{ut_n * 100 / ut_total:.2f}%"),
    ("Abnormal (A)", str(ut_a), f"{ut_a * 100 / ut_total:.2f}%"),
    ("Boundary (B)", str(ut_b), f"{ut_b * 100 / ut_total:.2f}%"),
    ("Execution Summary (Passed / Failed / Untested)",
     f"{ut_passed} / {ut_failed} / {ut_untested} (Total: {ut_total})",
     f"Coverage: {ut_cov:.2f}% | Success: {ut_succ:.2f}%"),
]
table(["Metric / Case Type", "Count", "Ratio / Rate"], UT_SUMMARY, [3850, 2600, 2600],
      "Table 5.1: Unit Test Summary", center_cols=(1, 2))
figure("unit_test_statistics.png", "Figure 5.1: Unit Test Statistics (from Report5_Unit Test_LockR.xls)")
para(rich(f"Note: All {ut_passed} non-Docker unit test cases across the {n_funcs} documented functions passed with zero failures on 14/12/2026. "
          f"The {ut_untested} Untested cases belong to F038 (`DroneOrderBookingService` / `DroneHomePickupFlowPostgresTest`), which requires a running Docker daemon for Testcontainers (previously verified 14/14 Passed on 10/12/2026 against Docker Desktop 28.5.1)."),
     jc="both", extra='<w:spacing w:before="40" w:after="80" w:line="260" w:lineRule="auto"/>')

H(3, "5.2 Integration, System and Acceptance Test Report")
P(f"System, integration and acceptance testing in Report5_Test Report_LockR.xlsx spans **{n_mods} functional and regression "
  f"modules** (**{st_total} test cases**) executed across **three formal testing rounds** aligned with the weekly meeting minutes:")
bullet(f"**Round 1 (28/09/2026 – 08/11/2026, Meetings 06–11, pre-Review 2):** {R1_S['mods']} active modules ({R1_S['act']} active TCs; "
       f"{R1_S['na']} later modules N/A) — **{R1_S['ps']} Passed**, **{R1_S['fl']} Failed**, **{R1_S['pd']} Pending** "
       f"(**{R1_S['cov']:.2f}% coverage**, **{R1_S['suc']:.2f}% pass rate**).")
bullet(f"**Round 2 (11/11/2026 – 07/12/2026, Meetings 12–15, post-Review 2 & Production Regression):** {R2_S['mods']} active modules "
       f"({R2_S['act']} active TCs; {R2_S['na']} December-final modules N/A) — **{R2_S['ps']} Passed**, **{R2_S['fl']} Failed**, "
       f"**{R2_S['pd']} Pending** (**{R2_S['cov']:.2f}% coverage**, **{R2_S['suc']:.2f}% pass rate**). Includes F3-G12 E2E (11/11), "
       "WF-04 real-device test (28/11), SEC-10/11 verification (30/11) and Production Regression (06–07/12, exposing 3 F3-G21 defects).")
bullet(f"**Round 3 (08/12/2026 – 13/12/2026, Meeting 16, Final Verification):** All **{R3_S['mods']} modules** (**{R3_S['act']} active TCs**, "
       f"0 N/A) — **{R3_S['ps']} Passed**, **{R3_S['fl']} Failed**, **{R3_S['pd']} Pending** (**{R3_S['cov']:.2f}% coverage**, "
       f"**{R3_S['suc']:.2f}% pass rate**). Verified all F3-G21 fixes (TC51-13, TC51-15, TC52-08 -> Passed), F2-G15 slowed PIN check, "
       "virtual kiosk rig (TC54-06), admin drone return & timeout (TC55-04/05), and Meeting 15–16 modules (M58–M62).")

ROUND_PROGRESSION = [
    ("Round 1 (28/09–08/11)", str(R1_S["mods"]), str(R1_S["act"]), str(R1_S["ps"]), str(R1_S["fl"]), str(R1_S["pd"]), str(R1_S["na"]), f"{R1_S['suc']:.2f}%"),
    ("Round 2 (11/11–07/12)", str(R2_S["mods"]), str(R2_S["act"]), str(R2_S["ps"]), str(R2_S["fl"]), str(R2_S["pd"]), str(R2_S["na"]), f"{R2_S['suc']:.2f}%"),
    ("Round 3 (08/12–13/12)", str(R3_S["mods"]), str(R3_S["act"]), str(R3_S["ps"]), str(R3_S["fl"]), str(R3_S["pd"]), str(R3_S["na"]), f"{R3_S['suc']:.2f}%"),
]
table(["Testing Round", "Active Mods", "Active TCs", "Passed", "Failed", "Pending", "N/A", "Pass Rate"],
      ROUND_PROGRESSION, [2250, 950, 950, 900, 850, 900, 850, 1400],
      "Table 5.2: Integration and System Test Progression (Rounds 1–3)", center_cols=(1, 2, 3, 4, 5, 6, 7))

def grp_row(label, lo, hi):
    ms = [m for m in D["modules"] if lo <= m["no"] <= hi]
    tot = sum(len(m["cases"]) for m in ms)
    ps = sum(1 for m in ms for c in m["cases"] if c["r3"]["res"] == "Passed")
    fl = sum(1 for m in ms for c in m["cases"] if c["r3"]["res"] == "Failed")
    pd = sum(1 for m in ms for c in m["cases"] if c["r3"]["res"] == "Pending")
    return (label, str(len(ms)), str(tot), str(ps), str(fl), str(pd))

ST_SUMMARY = [
    grp_row("Modules 1–45 (Core Functional, Admin Web, AI, BLE & Cabinet Controller)", 1, 45),
    grp_row("Module 46 (Locker Installation & Commissioning – F3-G12)", 46, 46),
    grp_row("Modules 47–53 (Production Regression WF-01 to WF-04)", 47, 53),
    grp_row("Modules 54–57 (Flows of 09–10/12/2026)", 54, 57),
    grp_row("Modules 58–62 (Meeting 15–16 Flows: Kiosk Send, XL, Storage, Wi-Fi, Audit)", 58, 62),
    ("Total (Round 3 Final)", str(n_mods), str(st_total), str(st_passed), str(st_failed), str(st_pending)),
]
table(["Scope Group", "Modules", "Total TCs", "Passed", "Failed", "Pending"], ST_SUMMARY,
      [4050, 1000, 1000, 1000, 1000, 1000], "Table 5.3: Round 3 System Test Summary by Scope Group",
      center_cols=(1, 2, 3, 4, 5))
figure("test_statistics.png", "Figure 5.2: Integration and System Test Statistics (from Report5_Test Report_LockR.xlsx)")

H(3, "5.3 Test Result and Defect Analysis")
P("During the project lifecycle, 25 implementation defects were logged in Report3_Project Tracking_LockR.xlsx (Defects "
  "sheet), of which **23 are Closed** via reviewed pull requests and **2 remain Pending** (active pickup PIN unique index "
  "F2-G10 and physical door sensor wiring on CAB-TU01). Across Rounds 2–3, the 3 UI/timezone defects exposed in Round 2 "
  "(TC51-13 rating stars, TC51-15 rejected ticket badge, TC52-08 IoT log UTC offset) were resolved by F3-G21 and verified "
  "**Passed** in Round 3 (10/12/2026). In Round 3 (final), the following "
  f"**{len(failed_cases)} Failed** test cases and **{len(pending_cases)} Pending** test cases remain open:")
table(["TC ID", "Module", "Test Case", "Observed Finding / Root Cause"], failed_cases,
      [1100, 1900, 2250, 3800], "Table 5.4: Open Failed Test Cases and Findings (Round 3)", center_cols=(0,))
table(["TC ID", "Module", "Test Case", "Reason Pending / Environmental Constraint"], pending_cases,
      [1100, 1900, 2250, 3800], "Table 5.5: Pending Test Cases and Constraints (Round 3)", center_cols=(0,))

# ====================================================================== package
zin = zipfile.ZipFile(TEMPLATE)
doc = zin.read("word/document.xml").decode("utf-8")
b0 = doc.index("<w:body>") + len("<w:body>")
b1 = doc.rindex("<w:sectPr")
head, inner, tail = doc[:b0], doc[b0:b1], doc[b1:]
if "<w:sdt>" in inner:
    cover = inner[:inner.index("<w:sdt>")]
else:
    # Split cleanly right before the Table of Contents paragraph (keeping the full Lock.R cover page)
    toc_pos = inner.index("Table of Contents")
    p_matches = [m.start() for m in re.finditer(r"<w:p[\s>]", inner[:toc_pos])]
    cover = inner[:p_matches[-1]]
cover = re.sub(r"Hanoi, August 2019", "Ho Chi Minh City, December 2026", cover)
assert "Ho Chi Minh City" in cover
if "rIdTdFooter" not in tail:
    tail = tail.replace("<w:sectPr>", '<w:sectPr><w:footerReference w:type="default" r:id="rIdTdFooter"/>', 1)
new_doc = head + cover + "".join(body) + tail

rels = zin.read("word/_rels/document.xml.rels").decode("utf-8")
# Remove any prior rIdTd* entries so re-running against an existing LockR docx stays clean
rels = re.sub(r'<Relationship\b[^>]*\bId="rIdTd[^"]*"[^>]*/>', '', rels)
rels = rels.replace("</Relationships>", "".join(
    f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
    f'Target="media/{os.path.basename(n)}"/>' for n, _, rid in media)
    + '<Relationship Id="rIdTdFooter" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" '
      'Target="footer1.xml"/></Relationships>')
ct = zin.read("[Content_Types].xml").decode("utf-8")
if 'Extension="png"' not in ct:
    ct = ct.replace("<Types ", '<Types ', 1).replace("</Types>", '<Default Extension="png" ContentType="image/png"/></Types>')
if '/word/footer1.xml' not in ct:
    ct = ct.replace("</Types>", '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-'
                                'officedocument.wordprocessingml.footer+xml"/></Types>')

# Align styles.xml with Reports 1–4: Calibri 11pt default, Heading1 #C00000 16pt, Captions Calibri 10pt italic #7F7F7F centered
styles = zin.read("word/styles.xml").decode("utf-8")
styles = re.sub(
    r'<w:rFonts\b[^/>]*/>',
    lambda m: '<w:rFonts w:ascii="Calibri" w:eastAsia="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>'
    if 'minorHAnsi' in m.group(0) or 'Times' in m.group(0) else m.group(0),
    styles,
)
# Replace any existing TableCaption / FigureCaption custom styles cleanly with RP1-RP4 exact spec
styles = re.sub(r'<w:style\b[^>]*w:styleId="(?:TableCaption|FigureCaption)"[^>]*>.*?</w:style>', '', styles, flags=re.S)
CAP = ('<w:style w:type="paragraph" w:customStyle="1" w:styleId="{id}"><w:name w:val="{id}"/><w:basedOn w:val="Normal"/>'
       '<w:next w:val="Normal"/><w:qFormat/><w:pPr>{ppr}<w:spacing w:before="100" w:after="100"/><w:jc w:val="center"/></w:pPr>'
       '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:i/><w:color w:val="7F7F7F"/>'
       '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>')
styles = styles.replace("</w:styles>", CAP.format(id="TableCaption", ppr="<w:keepNext/>")
                        + CAP.format(id="FigureCaption", ppr="") + "</w:styles>")

FOOTER = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/'
          'wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Calibri" '
          'w:hAnsi="Calibri" w:cs="Calibri"/><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
          '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>'
          '<w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')

from xml.etree import ElementTree as ET  # noqa: E402
for x in (new_doc, styles, rels, ct):
    ET.fromstring(x.encode("utf-8"))

zout = zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED)
skip_names = {"word/footer1.xml"} | {n for n, _, _ in media}
for it in zin.infolist():
    if it.filename in skip_names or re.match(r"word/media/td_\d+\.png$", it.filename):
        continue
    data = {"word/document.xml": new_doc, "word/_rels/document.xml.rels": rels, "[Content_Types].xml": ct,
            "word/styles.xml": styles}.get(it.filename)
    zout.writestr(it, data if data is not None else zin.read(it.filename))
zout.writestr("word/footer1.xml", FOOTER)
for n, data, _ in media:
    zout.writestr(n, data)
zout.close()
print("tables/figures written; scope rows", len(SCOPE), "->", OUTPUT)
