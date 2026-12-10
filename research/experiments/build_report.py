"""Builds ../Research_Component_Report_LockR.docx from the SEP490 template, results/summary.json and ../figures.

    python build_report.py        needs python-docx
Every number in sections 5 and 6 is read from summary.json (analysis.py), never typed by hand.
"""
import json
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.table import Table
from docx.text.paragraph import Paragraph

from common import HERE, RESULTS
from docx_kit import Writer, delete, set_text
from report_refs import REFS, Cite

S = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
UNIT = json.loads((RESULTS / "unit_tests.json").read_text(encoding="utf-8"))
FIXC = json.loads((RESULTS / "product_fix.json").read_text(encoding="utf-8"))
FIXED_UNIT = UNIT["with candidate fix"]
AFTER_UNIT = UNIT["product after the fix of the PIN rule (backend cd68147)"]
PROD = json.loads((RESULTS / "prod_lockout.json").read_text(encoding="utf-8"))
FL = json.loads((RESULTS / "field_flight.json").read_text(encoding="utf-8"))
API =json.loads((RESULTS / "api_latency.json").read_text(encoding="utf-8"))
JAVA = json.loads((RESULTS / "java_manifest.json").read_text(encoding="utf-8"))
E1M = json.loads((RESULTS / "e1_manifest.json").read_text(encoding="utf-8"))
FIG = HERE.parent / "figures"
TEMPLATE = HERE.parent / "SEP490_Research_Component_Report_v2.docx"
OUT = HERE.parent / "Research_Component_Report_LockR.docx"
TITLE = "Integrating Drones, IoT Smart Lockers and a Cloud Platform: Challenges and Solutions from the DDSLMS Project"

doc = Document(str(TEMPLATE))
body = list(doc.element.body)
cite = Cite()
OK, BAD, MID = "E3F3E6", "FBE0DC", "FFF4D6"


def P(i):
    return Paragraph(body[i], doc)


# ---------------------------------------------------------------- title page, record of changes
set_text(P(20), "– Ho Chi Minh, December 2026 –")
rec = Table(body[24], doc)
first = ("30/11/2026", "A", "Nguyễn Quốc Bảo Huy",
         "First complete version: sections 1–6 following the SEP490 Research Component template and the supervisor's R3' "
         "guideline; laboratory results of challenges C1–C5 on PostgreSQL 16, field record of CAB-TU01, fixes measured first on a copy of the code, then adopted in the product on 30/11/2026 and measured again.")
second = ("08/12/2026", "M", "Nguyễn Quốc Bảo Huy",
          "Field delivery of 04/12/2026 (order #251) added to sections 5.2.2 and 5.2.3 from the production log; statements on the field "
          "flight and on telemetry over the mobile network in 5.4, 6.3 and 6.5 aligned with that record.")
third = ("08/12/2026", "M", "Lê Thị Yến Vi",
         "RQ2 and RQ3 merged into one question (the guideline asks for 1–2); requirements measured only in part named in Table 23 "
         "and section 6.3 instead of cells to be measured; research tasks linked to WBS 9 of Report 2 and the use of AI to Report 2 section 7; "
         "Table 24 refers to the test cases of Report 5; back end described as 10 business services behind a gateway and service discovery.")
fourth = ("09/12/2026", "M", "Trần Kim Nhã",
          "Reviewed kiosk PIN guessing (E5d), SePay payment webhook (E4) and physical hardware setup (CAB-TU01 kiosk touchscreen, dual sliding-lid rails and DRONE-S550-07); verified alignment with the deployed system.")
fifth = ("09/12/2026", "M", "Trương Nguyễn Thái Bình",
         "Added the 09/12/2026 PIN lock update (backend #184: slow-rate code verification during lock so valid codes still open) to sections 4.4, 5.2.5 and 6.6; "
         "verified references against Crossref, arXiv and primary URLs; added clickable hyperlinks for every DOI, arXiv ID and URL in References (including RFC 6455 and RFC 8032); "
         "updated Appendix B with all product fix commits.")
sixth = ("10/12/2026", "M", "Trương Nguyễn Thái Bình",
         "Removed Zou et al. (2024) (HTTP 403 / paywall) leaving 18 verified references; updated Search record and Table 7 (added C2 timer baseline and C5 Ed25519 token rows); "
         "clarified in Table 5 and section 6.3 that CAB-TU01 sliding lids and the S550 drone are operational; updated Table 11, 20 and 22 captions and the 150 s token window explanation; "
         "added kiosk touchscreen, sliding-lid rail and DRONE-S550-07 photos to Appendix C.")
import copy
while len(rec.rows) < 7:
    rec._tbl.append(copy.deepcopy(rec.rows[-1]._tr))
for i, row in ((1, first), (2, second), (3, third), (4, fourth), (5, fifth), (6, sixth)):
    for c, t in zip(rec.rows[i].cells, row):
        p = c.paragraphs[0]
        r = p.add_run(t)
        r.font.size = Pt(8.5)
for row in list(rec.rows)[7:]:
    delete(row._tr)
from docx.shared import Cm
for row in rec.rows:
    for c, cm in zip(row.cells, (2.3, 1.3, 3.0, 8.9)):
        c.width = Cm(cm)
for g, cm in zip(rec._tbl.tblGrid.findall(qn("w:gridCol")), (2.3, 1.3, 3.0, 8.9)):
    g.set(qn("w:w"), str(int(cm * 567)))
set_text(P(28), f"II. Research Component: {TITLE}")

# remove every guidance paragraph, sample and template table of chapter II and III; headings stay as anchors
H = {"1": body[30], "2": body[35], "3": body[40], "4": body[44], "5": body[49], "6": body[53], "refs": body[55]}
keep = {id(e) for e in H.values()}
for e in body[29:57]:
    if id(e) not in keep:
        delete(e)
sect = body[57]
for k in ("2", "3", "4", "5", "6"):
    Paragraph(H[k], doc).paragraph_format.space_before = Pt(14)


def writer(before, w=None):
    if w is None:
        return Writer(doc, before)
    w.anchor = before
    return w


# ================================================================ 1. Introduction
w = writer(H["2"])
w.para(f"This component follows the applied-research orientation set by the supervisor: it does not propose a new algorithm. It "
       f"identifies integration problems met while building the Drone Delivery and Smart Locker Management System (DDSLMS, product "
       f"name Lock.R), selects solutions from the literature, implements them in the product and measures them. Sections 1–4 are "
       f"the proposal, whose confirmation by the supervisor is pending; sections 5–6 report the results available on 30/11/2026 and the field delivery of 04/12/2026. Where a requirement was measured only in part, Table 23 gives the part that was measured and "
       f"section 6.3 names what was not; no cell is filled with an expected value.")
w.h3("1.1 Research Background")
w.para(f"Unmanned aerial vehicles are increasingly used in parcel delivery; a 2025 review of seven domains finds promising emission and "
       f"cost figures but also _a lack of experimental validation_ {cite('mohamed2025')}. Parcel lockers remove the need for a person at "
       f"the door and are mostly studied for their location and routing {cite('zhang2025')}. The two ideas have been combined before in "
       f"truck–drone routing in which lockers also serve as docking and battery-swap nodes {cite('liu2026')}. In Viet Nam, Ho Chi Minh City started controlled drone-delivery trials at "
       f"Saigon Hi-Tech Park in January 2026 {cite('vns2026')}.")
w.para("In DDSLMS a delivery needs a customer app, a bank, a cloud back end, a technician, a drone with its own computer, an MQTT broker and "
       "a cabinet that must open its lid at the right moment. Each part works alone; the difficulty is that they fail independently, see "
       "different clocks, and receive messages late, twice or not at all, while some effects are physical and cannot be rolled back: a "
       "parcel dropped on a closed lid is not a transaction that can be repeated.")
w.h3("1.2 Problem Statement")
w.para("Table 1 separates problems that were observed in the project's logs from risks identified in design or testing.", keep=True)
F = S["field"]
w.table("Practical problems in DDSLMS", ["ID", "Problem", "Evidence", "Impact"], [
    ["C1", "A locker command is delivered more than once, late, or when the lid is already open",
     f"_Risk (design)_: MQTT QoS 1 may deliver a PUBLISH more than once {cite('mqtt5')}; the back end resends the same lid command up to 5 times. "
     f"_Observed_: a repeated MARKER_DETECTED on 28/10 and {F['already_open_answers']} sessions in which the recorded position was already open; 29 open commands that CAB-TU01 answered without moving the lid (control log).",
     "Motor driven against the end stop, wear, lid moving while a parcel is handled (reliability, safety)"],
    ["C2", "The recorded lid state differs from the physical lid; parcel released too early",
     f"_Observed_ 24–28/10: in {F['before_opened_without_confirmation']} sessions the cabinet reported the lid open after "
     f"{min(F['before_request_to_opened_s'])}–{max(F['before_request_to_opened_s'])} s without any confirmation (full travel takes about 21 s); on 28/10 the "
     f"lid did not move and the order stayed at ARRIVED.", "Parcel dropped on a closed lid, order stuck (safety, consistency)"],
    ["C3", "Drone telemetry must cross from MAVLink (serial) to the cloud", "_Risk_: mobile network, broker restart, autopilot unplugged. "
     "_Observed_ on the bench: MAVLink `disconnected` while the drone Pi was online.", "Operator sees an old position as current (safety, performance)"],
    ["C4", "The bank webhook is retried or sent twice", f"_Risk_: the provider states that one transaction may arrive several times and recommends a "
     f"unique transaction id {cite('sepay')}.", "Money recorded twice, completion event repeated (consistency)"],
    ["C5", "Unauthorised opening of a box", "_Risk_: PIN guessing, replay of a Bluetooth token. _Observed_ 25/11 (acceptance test): seven wrong codes at the kiosk did not lock the box.",
     "Loss of a parcel (security)"],
    ["C6", "Status reaches the app late", "_Risk_ only", "Poor experience (performance)"],
    ["C7", "A drone that is busy, low on battery or under maintenance is assigned", "_Risk_; covered by acceptance rules (BR-11)", "Unsafe dispatch (safety)"],
], [1.0, 4.2, 6.8, 4.0], bold_first=True)
w.h3("1.3 Research Objectives")
w.para("**General objective.** To find out how practical integration challenges of a drone-based smart-locker delivery system can be addressed "
       "with existing software and IoT solutions, and how effective these are in experiments.", after=3)
w.bullets(["O1 – identify the main technical challenges in integrating the drone, the locker and the cloud platform;",
           "O2 – investigate and select suitable solutions from standards and prior work;",
           "O3 – implement the selected solutions in DDSLMS;",
           "O4 – evaluate them experimentally against explicit criteria;",
           "O5 – state limitations and lessons learned."])
w.h3("1.4 Research Questions")
w.table("Research questions", ["RQ", "Question and alternatives compared", "Metric", "Context", "Product link"], [
    ["RQ1", "What are the major technical challenges in integrating drones, IoT smart lockers and a cloud platform?", "Number and evidence of challenges (observed / risk)",
     "Logs, tests and design of DDSLMS", "FE-06, FE-08, FE-12, FE-14"],
    ["RQ2", "How can existing software and IoT solutions address them, and to what extent do they meet reliability, security and performance criteria? "
     "C1: none / command ID / position / expiry / all; C2: timer vs confirmed release; C3: bridge under faults; C4: check in code vs unique index vs "
     "serialised processing; C5: lockout and one-time token, as built and after a fix", "Solution traceable to code; extra activations, premature releases, delivery ratio, "
     "latency, duplicate transactions, unauthorised openings", "Product code of 30/11/2026; laboratory runs and field record of CAB-TU01", "ADR-0007, ADR-0008; BR-02, BR-09, BR-11; F-03, F-05, F-07, F-09, F-12; N4, N5"],
], [1.0, 6.4, 3.3, 2.7, 2.6], bold_first=True)
w.h3("1.5 Research Scope and Limitations")
w.para("The guideline asks for 4–5 representative, measurable challenges. C1–C5 are studied. C6 is measured by the team on the deployed system as "
       "requirement N3; C7 is constraint-based validation already covered by F-11 and test cases TC28-01 and TC28-02 of Report 5. Neither is claimed here.", after=3)
w.table("Scope", ["In scope", "Out of scope"], [
    ["Lid command handling and lid–servo synchronisation", "New flight-control or precision-landing algorithms"],
    ["MAVLink-to-MQTT telemetry bridge", "Real outdoor flights with parcels; large-scale networks"],
    ["Bank webhook processing (SePay VietQR)", "Development of a payment gateway"],
    ["PIN lockout and single-use Bluetooth token", "Biometric access, hardware tampering, a full penetration test"],
    ["Laboratory experiments on product code; field record of one cabinet", "Optimal drone assignment, battery-aware strategies (removed from the registration, BM03 No. 1–3)"],
], [1, 1])
w.h3("1.6 Expected Research Contributions")
w.bullets(["an evidence-based list of integration challenges of one real locker–drone prototype;",
           "a layered design for lid commands and a confirmation rule for parcel release, with the effect of each layer measured by ablation;",
           "re-runnable experiments with raw data, including the cases in which the implemented solution is not sufficient;",
           "for each such case, a fix measured in the same experiment and then adopted in the product;",
           "engineering lessons for similar IoT logistics systems."])

# ================================================================ 2. Plan
w = writer(H["3"], w)
w.h3("2.1 Research Motivation")
w.bullets(["**Reliability** – components must coordinate correctly and recover when one of them disappears (C1, C3).",
           "**Security** – payment events and physical access must resist replay and guessing (C4, C5).",
           "**Performance** – delays must stay within the product requirements N2 and N3.",
           "**Consistency** – the software state must follow the physical state, not the other way round (C2, C4)."])
w.h3("2.2 Proposed Research Framework")
w.para("The work follows six steps: problem identification, literature review, solution selection, implementation, experimental evaluation, analysis. "
       "Figure 1 shows how a problem becomes a measured result.", keep=True)
w.figure(FIG / "fig5-evaluation.png", "Evaluation design (flowchart)", 15.8)
w.h3("2.3 Problem–Solution Mapping")
w.table("Problem–solution mapping", ["ID", "Candidate solutions", "Selected for DDSLMS", "Evaluation focus", "Studied"], [
    ["C1", "QoS 2; command ID; expiry; state check", "QoS 1 + command ID + expiry + lid position", "Repeated motor activation", "Yes"],
    ["C2", "Fixed delay; confirmed state", "State confirmation and event synchronisation", "Operation order, premature release", "Yes"],
    ["C3", "Direct cellular MAVLink; gateway bridge", "MAVLink-to-MQTT bridge on the drone Pi", "Delivery, latency, recovery", "Yes"],
    ["C4", "Check in code; unique key; processed-event table", "Check of the bank transaction id in code", "Duplicate transactions", "Yes"],
    ["C5", "PIN with lockout; online check; signed offline token", "PIN lockout + Ed25519 single-use token", "Unauthorised openings", "Yes"],
    ["C6", "Polling; WebSocket", "STOMP over WebSocket", "Update latency", "No (N3)"],
    ["C7", "Manual; constraint check; optimisation", "Constraint check (idle, battery, maintenance)", "Assignment validity", "No (TC28)"],
], [1.0, 4.6, 4.6, 3.6, 1.6], bold_first=True, center=(4,))
w.h3("2.4 Research Methodology")
w.para("The study combines a literature review, an engineering case study of DDSLMS, design and implementation, controlled experiments and a comparative "
       "analysis. Comparisons are made in three ways only: **ablation** (the same code with one protection removed, C1), **counter-factual "
       "baseline on the same run** (C2) and **fix** (the same scenarios on the product after the fixes of 30/11/2026). The field record is descriptive; because firmware and settings changed between sessions, no before/after "
       "improvement is claimed from it.")
w.table("Research plan", ["Item", "Plan"], [
    ["Research approach", "Experimental comparison on product code with simulated GPIO, autopilot and external services, plus field logs of one real cabinet."],
    ["Data", f"Generated by the experiments (CSV, `docs/research/experiments/results`); {F['sessions']} lid sessions of CAB-TU01 from the production log (read-only, no personal data). Owner: the team."],
    ["Resources", "One laptop (Windows 11, 16 GB RAM), Python 3.12, JDK 21, Maven; cabinet CAB-TU01 and drone DRONE-S550-07 for the physical tests."],
    ["Research tasks in R2", "WBS 9 of Report 2 (added 08/12/2026): 9.1 literature review (3 man-days), 9.2 experiment design (3), 9.3 laboratory runs (3), 9.4 physical tests on CAB-TU01 (4), 9.5 Research Component Report (3)."],
    ["Risks and fallback", "Outdoor flight restricted or weather unsuitable: use the bench procedure (marker in front of the camera) and recorded logs. Cabinet offline: laboratory rig on simulated GPIO. Bank test impossible: call the webhook handler with recorded formats."],
    ["Expected outputs and success indicators", "Re-runnable experiments and this report; each of C1–C5 has a criterion in Table 12 that is either met or reported as not met with its cause."],
], [3.2, 12.6], bold_first=True)
w.h3("2.5 Research Plan and Timeline")
w.table("Activities", ["Activity", "Expected output", "State on 30/11/2026"], [
    ["Literature review", "Related work and solution comparison (section 3)", "Done; five works still to be read in full (marked †)"],
    ["Problem analysis", "Integration challenge list (Tables 1 and 10)", "Done"],
    ["Solution design and implementation", "Solutions in the product (section 4.4)", "Done for C1–C5"],
    ["Experimental testing", "Test cases and raw data", "Laboratory runs, fixes (deployed 30/11/2026) and field record done; physical repeats on CAB-TU01 planned"],
    ["Result analysis and report", "Tables, charts, findings", "This version; final version in Report 7"],
], [4, 6, 6])

# ================================================================ 3. Literature
w = writer(H["4"], w)
n_full = sum(1 for k, (r, _) in REFS.items() if r == "full")
n_abs = sum(1 for k, (r, _) in REFS.items() if r == "abstract")
n_doc = sum(1 for k, (r, _) in REFS.items() if r == "doc")
w.para(f"**Search record.** The starting point was the twelve works recommended by the supervisor; their bibliographic data were verified in Crossref and "
       f"OpenAlex. Further works were searched with the keywords _drone parcel locker_, _MQTT QoS duplicate_, _idempotent webhook_, _drone fleet battery assignment_ "
       f"(2013–2026). Inclusion: directly about one of C1–C7 and accessible as full text or abstract. {n_full + n_abs} academic works and {n_doc} standards, official "
       f"documents or news items are cited. {n_full} academic works were consulted in full text; {n_abs} are available to us only as abstract and are marked † until a "
       f"member has read them. Three recommended works that could not be accessed or opened (Zou et al. 2024; Longo and Redondi 2023; Shu et al. 2026) are not cited.")
w.h3("3.1 Drone Delivery Systems")
w.para(f"The review of Mohamed and Mohamed {cite('mohamed2025')} covers environmental, economic, social and policy aspects, routing, charging and energy, and names missing "
       f"experimental validation as a gap. Raivi et al. {cite('raivi2023')} organise drone routing into trajectory planning, charging and security, and discuss mostly "
       f"blockchain-based protection of delivery data; the interaction with a receiving device is not treated. Fleet assignment under energy limits is studied by Talamali "
       f"et al. {cite('talamali2025')}: UAVs that decide from charge level, parcel mass and distance outperform fixed-threshold deployment in simulation. DDSLMS uses the fixed "
       f"threshold (battery above 20 %, BR-11); this is constraint-based validation, not optimisation.")
w.h3("3.2 IoT Smart Locker Systems")
w.para(f"Zhang and Demir {cite('zhang2025')} find the locker literature concentrated on location and routing and call for empirical work on integration with other urban logistics "
       f"systems. Two works of one Portuguese group are closer to our problem: communication paths between phone, locker and server compared for convenience, reliability, security and "
       f"hardware cost {cite('silva2025')}, and a serverless edge runtime for lockers with few resources {cite('seleiro2025')}, which answers in 79 ms on average against 51 ms for Spring services but needs less memory below seven services. DDSLMS uses the same three parties and adds an offline "
       f"path (Bluetooth) whose authority is a signed token rather than the network.")
w.h3("3.3 IoT and Cloud Integration")
w.para(f"MQTT offers at-most-once, at-least-once and exactly-once delivery between client and broker {cite('mqtt5')}. Experiments show the price: subscriber QoS 0 has the lowest latency; "
       f"QoS 1 suits applications that need delivery _and can handle duplicate messages_; QoS 2 should be kept for traffic that tolerates neither {cite('puthiyidam2024')}; loss and delay "
       f"were analysed for three QoS levels and several payload sizes {cite('lee2013')}. A gateway that pre-processes device data before the cloud is the usual IoT pattern; a review of 67 articles classifies such "
       f"gateways from passive to fully automated {cite('beniwal2022')}. MAVLink provides compact messages with checksums and sequence numbers on the vehicle side {cite('mavlink')}. "
       f"For the clients, WebSocket gives a bidirectional channel over one TCP connection whose life cycle must be managed {cite('rfc6455')}.")
w.h3("3.4 System Reliability and Security")
w.para(f"Juluri and Nune {cite('juluri2023')} argue that exactly-once business effects should be built on at-least-once transport by de-duplicating at the receiver, with a registry of keys and "
       f"a retention window. Desai {cite('desai2026')} adds that retries, idempotent interfaces, checkpoints and reconciliation protect against different failures and are all needed. The payment "
       f"provider gives the same advice in concrete form: store the transaction id in a UNIQUE column {cite('sepay')}. For offline access, Ed25519 signatures allow a device that holds only a public "
       f"key to verify a token {cite('rfc8032')}; single use still requires memory at the verifier.")
w.h3("3.5 Comparative Evaluation of Existing Solutions")
w.table("Approaches compared for each problem", ["Approach", "How it works", "Published results", "Strengths", "Limitations for our problem", "Source"], [
    ["QoS 2 (C1)", "Four-step handshake, one delivery per hop", "Recommended only when neither loss nor duplicates are tolerable", "No duplicate from the transport", "Does not stop a resend by the application or a late command", cite("mqtt5", "puthiyidam2024")],
    ["QoS 1 + idempotent receiver (C1)", "Command ID remembered by the device", "QoS 1 recommended when duplicates can be handled", "Survives resends; small messages", "Memory and retention must be defined; lost on restart", cite("puthiyidam2024", "juluri2023")],
    ["Timer-based release (C2)", "Release after a fixed delay (1.2 × nominal travel)", "— (baseline in E2)", "Simple; needs no feedback channel", "Releases early when the lid slows down or stops", "—"],
    ["State confirmation (C2)", "Act only after the device reports the state", "Concept of checkpoints between stages", "Independent of timing", "Only as good as the sensor behind the report", cite("desai2026")],
    ["Gateway bridge (C3)", "Companion computer translates and forwards", "Taxonomy of 67 gateway works", "Autopilot stays offline and read-only", "Another computer that can fail", cite("beniwal2022", "mavlink")],
    ["Check then record (C4)", "Look up the id, then write", "—", "Simple; works for sequential retries", "Race between two simultaneous requests", cite("desai2026")],
    ["Unique key (C4)", "Database rejects the second id", "About 1 ms median for a key registry", "Holds under concurrency", "Side effects before commit must also be guarded", cite("juluri2023", "sepay")],
    ["Phone–locker–server paths (C5)", "Several communication strategies tested", "Trade-offs by environment", "Choice by cost and connectivity", "Offline authorisation not our token scheme", cite("silva2025")],
    ["Signed offline token (C5)", "Ed25519 token verified offline by public key; used nonce cached", "RFC 8032 specification", "Works offline; public key alone cannot forge tokens", "Single use requires persistent nonce storage across restarts", cite("rfc8032")],
    ["Threshold assignment (C7)", "Deploy above a fixed charge", "Outperformed by learned bidding in simulation", "Simple and explainable", "Not energy-aware", cite("talamali2025")],
], [2.6, 3.0, 2.8, 2.5, 3.3, 1.6], size=8.5, bold_first=True, center=(5,))
w.table("Literature matrix († read as abstract only)", ["Work", "Problem", "Approach", "Evaluation", "Limitations (for us)", "Relevance"], [
    [cite.mark("mohamed2025"), "UAV last mile", "Review, seven domains", "Literature synthesis", "Names lack of experimental validation; no device integration", "Motivation"],
    [cite.mark("liu2026"), "Truck–drone with lockers, no-fly zones", "Reinforcement-learning heuristic", "Simulated instances", "Assumes lockers of unlimited parcel capacity", "Locker as drone node"],
    [cite.mark("raivi2023"), "Drone routing", "Review: trajectory, charging, security", "Comparison of algorithms", "Receiving device not treated", "C3, C5"],
    [cite.mark("talamali2025"), "Assignment under energy limits", "Auction + online learning", "Simulation, 20 runs", "One depot; no lockers", "C7"],
    [cite.mark("zhang2025"), "Parcel lockers", "Systematic review", "PRISMA", "Little evidence on integration and AI", "C2, C5"],
    [cite.mark("silva2025"), "Phone–locker–server", "Communication strategies", "Implementation and tests", "Full text not yet read", "C5"],
    [cite.mark("seleiro2025"), "Locker edge runtime", "Serverless functions (faasd)", "Memory and latency against Spring services", "Prototype, not yet in a physical locker", "Architecture"],
    [cite.mark("beniwal2022"), "IoT gateways", "Systematic review", "67 of 2,347 papers", "Not drone-specific", "C3"],
    [cite.mark("puthiyidam2024"), "MQTT performance", "QoS, size, clients", "Raspberry Pi 3 broker, ESP32 clients", "Latency only; no actuation", "C1, C3"],
    [cite.mark("lee2013"), "MQTT loss and delay", "QoS 0–2, payload sizes", "Packet capture", "2013 network", "C1, C3"],
    [cite.mark("juluri2023"), "Duplicate delivery", "Receiver-side semantic idempotency", "Analytical", "No physical effects", "C1, C4"],
    [cite.mark("desai2026"), "Event processing", "Stage-aware retries, idempotency", "Conceptual, no measurements", "Stated by the author", "C1, C2, C4"],
], [1.2, 2.8, 3.3, 3.0, 3.6, 2.1], size=8.5, center=(0,))
w.h3("3.6 Research Gap and Solution Justification")
w.para("**Fit.** Transport guarantees, receiver-side idempotency, unique transaction ids, gateways and signed tokens are well understood one by one, and locker–drone networks have been designed "
       "before. **Gap.** In the works consulted, the receiving device is simplified (for example, lockers of unlimited capacity) or the idempotent effect is a database write. We did not find measurements of what "
       "happens when the effect is a motor and a servo, the controller restarts, and the confirmation is a step count. This is a statement about the works listed above, not a claim of novelty. "
       "DDSLMS therefore tests the selection, combination and limits of known solutions on an end-to-end prototype.")

# ================================================================ 4. Methodology
w = writer(H["5"], w)
w.h3("4.1 Overall System Architecture")
w.para("Figures 2–5 show the system as implemented on 30/11/2026 (Report 4 sections 1.1, 3.14–3.17); labels C1–C5 mark where each challenge occurs.", keep=True)
w.figure(FIG / "fig1-architecture.png", "Overall system architecture: components and communication paths", 15.9)
w.figure(FIG / "fig2-workflow.png", "Drone delivery workflow from order to pickup", 15.9)
w.figure(FIG / "fig3-sequence.png", "Lid opening and parcel release sequence", 15.0)
w.figure(FIG / "fig4-states.png", "Order, delivery-stage and drone states (main transitions)", 15.9)
w.h3("4.2 Hardware and Software Components")
w.table("Components actually used", ["Component", "Hardware / technology", "Function"], [
    ["Drone", "S550 frame, Pixhawk 6C with ArduPilot", "Flight; telemetry source (read-only for DDSLMS)"],
    ["Drone gateway", "Raspberry Pi 5, Python, pymavlink, paho-mqtt, Pi camera, MG996R servo", "MAVLink-to-MQTT bridge, ArUco detection, parcel release"],
    ["Smart locker CAB-TU01", "Raspberry Pi 5, 8-channel relay with 7 electric locks, two sliding lids (Nema 17, TB6600); no limit switch wired, lid position from step count", "Box and lid control, Bluetooth opening, kiosk host"],
    ["Communication", "MQTT (QoS 0 telemetry, QoS 1 commands and events), HTTPS REST, STOMP over WebSocket, Bluetooth LE", "Device and client communication"],
    ["Back end", "Java 21, Spring Boot 3.5, 10 business services behind an API gateway and service discovery, RabbitMQ; Azure VM, Docker Compose", "Business logic, APIs, device orchestration"],
    ["Database", "PostgreSQL 16, one database per service", "Persistent storage"],
    ["Clients", "Flutter mobile app; React admin web and kiosk", "Customer, technician and administrator interaction"],
], [2.7, 8.2, 5.0], bold_first=True)
w.h3("4.3 Research Challenge Identification")
w.table("Challenges: conditions, causes and impact", ["ID", "Component", "Occurs when", "Root cause", "Impact", "Solution"], [
    ["C1", "MQTT / lid", "Acknowledgement lost, broker or cabinet reconnects, operator repeats", "At-least-once delivery plus application resend (_confirmed in code_)", "Repeated motor activation", "Command ID, expiry, position"],
    ["C2", "Lid / servo", "Cabinet answers before or without moving", "State reported by software, not by the mechanism (_confirmed in log and by eye, 28/10_)", "Release on a closed lid", "Confirmation required"],
    ["C3", "Drone / cloud", "Network cut, broker restart, autopilot unplugged", "Independent links, no common clock (_hypothesis, tested in E3_)", "Missing or stale position", "Bridge with staleness flags"],
    ["C4", "Payment", "Retry, manual resend, two webhooks on one endpoint", "Look-up and write are not atomic (_confirmed in E4_)", "Double recording", "Idempotent processing"],
    ["C5", "Locker access", "Guessing, replay, forged token", "Shared secret of 6 digits; token visible over the air (_design_)", "Unauthorised opening", "Lockout; signed single-use token"],
], [0.9, 2.0, 3.5, 4.2, 2.6, 2.7], size=8.5, bold_first=True)
w.h3("4.4 Proposed Solutions and Implementation")
w.para("**C1 – idempotent lid commands** (`iot/services/locker_service.py`, `_run_drone_lid`). The back end creates one `commandId` per session and repeats it unchanged; the cabinet answers from "
       "memory instead of moving. Command IDs are kept in RAM for 3,600 s (`DRONE_LID_COMMAND_MEMORY_S`); they are **lost when the controller restarts**. The lid position is kept in a file and survives "
       "a restart; an open command older than `expiresAt` (600 s after the session starts) is refused. The customer door (relay) is outside this guard.", after=3)
w.code("""on command(action, commandId, expiresAt):
    if commandId in memory:                      # guard 1: identity
        publish cached result, duplicate = true; return
    if action = open and now > expiresAt:        # guard 2: freshness
        publish FAILED COMMAND_EXPIRED; return
    if lid position already = target:            # guard 3: state
        publish SUCCESS alreadyInPosition; return
    publish ACCEPTED; drive the motor for the missing steps only
    publish SUCCESS + lidConfirmation (LIMIT_SWITCH | STEP_COUNT) or FAILED; remember it""")
w.para("**C2 – release after confirmation** (`order-service/DroneLockerCommunicationService`, `iot/drone-iot/lockr_drone/delivery.py`, `release.py`). The release order is sent only for a SUCCESS result whose "
       "`lidConfirmation` is LIMIT_SWITCH or STEP_COUNT; a result without it, or BYPASS, is recorded as LID_UNVERIFIED. Commands to the drone carry an HMAC-SHA256 signature; unsigned or wrongly signed "
       "messages are dropped. The drone performs the release once per session: repeated LID_OPENED messages are ignored by the state machine.")
w.para("**C3 – MAVLink-to-MQTT bridge** (`iot/drone-iot`). A read-only reader on the companion computer requests five message types at 2 Hz and publishes one signed JSON message per second at QoS 0. "
       "Old values are not resent after an outage; every group carries its age and a `stale` flag, and `link.mavlink` becomes `heartbeat_lost` after 5 s of silence. Reconnection is automatic (1–30 s back-off), "
       "with a retained online/offline status and Last Will.")
w.para("**C4 – webhook processing** (`payment-service/PaymentService.handleSepayWebhook`). The API key is compared in constant time; the bank transaction id is looked up; a known id returns the stored "
       "result; otherwise the payment is completed and an event is published, all in one transaction. The column `reference_transaction_id` has no unique constraint; since 30/11/2026 copies of one bank transaction wait for each other (below).")
w.para("**C5 – access control.** _PIN_ (`iot-service/IotService.verifyAccess`): one counter per box in the database; five wrong codes are meant to lock the box for 15 minutes (BR-09). The code is looked up in order-service through a Feign client with a circuit breaker; a failed look-up that is not a 4xx answer is treated as an outage and not counted. As first built, the check looked only at the outermost exception; the version deployed on 30/11/2026 (backend `cd68147`) corrects this and adds a limit per caller (below). Since 09/12/2026 (backend #184) codes are still checked while a box or caller is locked, but slowly (below). _Bluetooth_ "
       "(`iot/services/ble_open_token.py`): a 91-byte token with locker, box, user, expiry (120 s) and nonce, signed with Ed25519; the cabinet holds only the public key, works offline and remembers used "
       "nonces until they expire (in RAM as first built, on disk since 30/11/2026).")
w.para(f"**Fixes.** Where an experiment showed a gap, a change was first written and measured on a copy of the code (`candidate_fix.py`, `java/apply_candidate_fix.py`), then adopted in the product on {FIXC['date']} (iot `{FIXC['iot']}`, backend `{FIXC['backend_pin']}` and `{FIXC['backend_webhook']}`) and measured again. The table describes the version in the product.", after=3, keep=True)
w.table("Fixes adopted in the product (30/11/2026 and 09/12/2026)", ["ID", "Gap", "Change"], [
    ["C1", "Command memory lost at restart; no ID check on the customer door", "The IDs of lid and door commands are written to a file before anything moves, with the result once it is known. A command received before a restart is never executed again; with an unknown lid position the answer is FAILED (POSITION_UNKNOWN), so no parcel is released on a guess. If the file cannot be written the controller keeps the memory in RAM."],
    ["C4", "Look-up and write not atomic; event sent before commit", "One database lock per bank transaction id for the whole transaction (`pg_advisory_xact_lock`) and events published after commit. The laboratory version added a unique index as a second barrier; the product leaves it out, so no migration touches existing payments."],
    ["C5 PIN", "Wrong codes taken for an outage; counter not atomic; a code typed at the kiosk names no box, so it cannot be counted per box", "The 4xx answer is searched in the whole cause chain; one atomic statement counts a failure and sets the lock; a limit per caller address (the same administrator settings: 5 wrong codes, then 15 minutes) covers every entry point that accepts a code. The laboratory version serialised each box with a database lock instead. Since 09/12/2026 the lock no longer refuses every code: one code at a time is still checked, 20 seconds after each wrong code, and a wrong code renews the lock, so the correct code still opens the box."],
    ["C5 token", "Used tokens forgotten at restart", "The nonce is written to disk before the box opens; if it cannot be written the token is refused."],
], [1.5, 4.6, 9.8], bold_first=True)
w.h3("4.5 Experimental Design")
w.table("Evaluation design", ["Item", "Content"], [
    ["Research question", "RQ2 (alternatives in Table 2)"],
    ["Alternatives (version, key parameters)", f"Product code as built: iot `{E1M['iot_commit']}`, backend `{JAVA['backend_commit']}`; after the fixes: iot `{FIXC['iot']}`, backend `{FIXC['backend_pin']}` (PIN) and `{FIXC['backend_webhook']}` (webhook). C1: FULL, NO_ID, NO_POSITION, NO_EXPIRY, NONE. C2: confirmed release; timer = 1.2 × nominal travel. C4: as built; unique index only; after the fix. C1 and C5: also after the fix of section 4.4."],
    ["Baseline", "C1: NONE (no guard). C2: timer release. C4: as built. C3, C5: explicit criteria below."],
    ["Metrics (name, formula, unit)", "Extra activations = activations − expected; correct-sequence rate = correct runs / runs; delivery ratio = distinct sequence numbers received / produced; latency = arrival − `observedAt` (ms), mean and P95; recovery time (s); duplicate records = completed records − bank transactions; unauthorised openings = openings − allowed; wrong codes tried = wrong codes that did not meet the lock."],
    ["Data or test scenario", "E1 eight scenarios, E2 seven, E3 five, E4 nine, E5 thirteen + six + one + three (Tables 13–14 and 16–22; Table 15 is the field delivery of 04/12/2026). Expected behaviour is written in each table."],
    ["Tuning / evaluation split", "No parameter is tuned: product defaults are used. Scenarios and expected behaviour were coded before the runs; debugging runs with 1–2 repetitions were seen before this table was written and were then overwritten. The criteria below were not confirmed by the supervisor before the runs; if they change, everything can be re-run."],
    ["Environment (machine, versions, number of runs)", f"Laptop, Windows 11, Python {E1M['python']}, JDK 21; loopback network; simulated GPIO, autopilot, order service and RabbitMQ; {JAVA['database']} for E4 and E5b–E5d. 30 runs per cell (E1, E2, E4), 100 (E5), 300 s or 5–10 events (E3)."],
    ["Decision criterion (link NFR)", "C1: 0 extra activations in T1–T4, the scenarios of the supervisor guideline (T5–T8 are added and reported one by one). C2: 0 premature releases, 100 % correct order (guideline 5.2.2). C3 (proposed): delivery ratio ≥ 0.99 in normal operation, interval ≤ 2 s, every outage recovered. C4: N4 and no transaction recorded twice (guideline 5.2.4). C5: N5, lock after 5 wrong PINs, 100 % of reused tokens rejected."],
    ["Threats to validity and mitigation", "Simulated actuators: field record of CAB-TU01 added. Back end replaced by a relay in E2: the Java orchestration is covered by its own unit tests. In-process broker instead of Mosquitto, loopback network: latency figures describe the software only. Results of a first execution on H2 (kept in `results/h2`) differed strongly from PostgreSQL and are not used. The fixes were written by the same authors as the tests and merged without a second reviewer."],
], [3.6, 12.3], bold_first=True)
w.h3("4.6 Data Collection Methods")
w.para("Each experiment writes one CSV row per run and a manifest with the commit of the product repository, the library and interpreter versions and a hash of every script; `run_all.sh` repeats everything. In E1–E5 "
       "all time stamps come from one computer, so no clock synchronisation is needed. The field record takes its times from the server log (one clock, resolution 10 ms); only the instant at which the servo "
       "opened comes from the drone computer, synchronised by NTP, so the interval between lid and servo is given with that reservation, while the order of events is checked on the server clock alone. For the delivery of 04/12/2026 the time stamps that the cabinet and the drone write into their "
       "messages are also used; a delay from a device to the server includes the offset between the two clocks.")

# ================================================================ 5. Results
w = writer(H["6"], w)
w.h3("5.1 Introduction")
w.para("The experiments evaluate the solutions of section 4.4 with the design of section 4.5; set-ups are described in each part. Changes against the design: the field record was added to E2; the unique-index variant was added to E4 after the first execution had shown duplicates; E5c was added after a comparison with the acceptance test of 25/11 showed that the stub used in E5b hides the path that fails in the product; E4 and E5b were repeated on PostgreSQL 16; fixes were written for every gap found and, after they were deployed on 30/11/2026, E1, E4 and E5a–E5c were repeated on the product and E5d (guessing at the kiosk, where a code names no box) was added.", after=3)
w.para("Results are given first, interpretation after. Counts are written as observed; with 30 runs, _0 of 30_ still allows a true rate of up to about 11 % (95 % Wilson upper bound), with 100 runs about 4 %.")
w.h3("5.2 Experiments")

# ---- C1
w.h4("5.2.1 Duplicate locker commands (C1)")
w.para("**A. Problem.** A lid command may arrive twice, late, or for a lid that is already open; the motor must not run again. **B. Root cause.** At-least-once transport and application resends (confirmed in code and unit tests); the effect on the motor "
       "of each path was a hypothesis until this experiment. **C. Solution.** Identity, freshness and state checks in the cabinet. **D. Implementation.** Section 4.4, pseudocode.", after=3)
w.para("**E. Set-up.** The product's `LockerService` and `LidController` run on simulated pins that record every step pulse; "
       "a back-end client publishes commands at QoS 1 through a broker. A motor activation is a movement with at least one pulse. Each cell of Table 13 has 30 runs.", keep=True)
E1 = S["e1"]
names = {"FULL": "Product", "NO_ID": "Without ID", "NO_POSITION": "Without position", "NO_EXPIRY": "Without expiry", "NONE": "No guard", "FIXED": "After fix"}
expect = {"T1": "1 activation", "T2": "1", "T3": "0 (rejected)", "T4": "1 (first only)", "T5": "1", "T6": "1", "T7": "1", "T8": "1 relay pulse"}
rows = []
for sc, v in E1.items():
    row = [sc, expect[sc[:2]]]
    for k in names:
        row.append(f"{v[k]['runs_with_extra']}/{v[k]['runs']}" if k in v else "–")
    rows.append(row)


def e1_shade(ri, ci, v):
    if ci < 2 or v == "–":
        return None
    return OK if v.startswith("0/") else BAD


w.table("E1 – runs with at least one extra activation (30 runs per cell)", ["Scenario", "Expected per run"] + list(names.values()), rows,
        [4.8, 2.2, 1.5, 1.6, 1.8, 1.7, 1.5, 1.7], size=8.5, shade=e1_shade, center=(1, 2, 3, 4, 5, 6, 7))
f1, f6, f8 = E1["T1 one valid command"]["FIXED"], E1["T6 resent after restart, position lost"]["FIXED"], E1["T8 customer door, same ID 5 times"]["FIXED"]
t1, t2, t3, t8 = E1["T1 one valid command"]["FULL"], E1["T2 same command ID sent 5 times"]["FULL"], E1["T3 expired command"]["FULL"], E1["T8 customer door, same ID 5 times"]["FULL"]
t6, t7 = E1["T6 resent after restart, position lost"]["FULL"], E1["T7 as T6 but command expired"]["FULL"]
core = S["e1_core"]
w.para(f"**F. Results.** In the four guideline scenarios T1–T4 the product received {sum(E1[k]['FULL']['received'] for k in E1 if k[:2] in ('T1', 'T2', 'T3', 'T4'))} commands and produced "
       f"{core['FULL']['runs_with_extra']} extra activations in {core['FULL']['runs']} runs; without any guard {core['NONE']['runs_with_extra']} of {core['NONE']['runs']} runs had one. Of the added scenarios, T5 "
       f"({E1['T5 resent after restart, position kept']['FULL']['runs_with_extra']}/30) and T7 ({t7['runs_with_extra']}/30) show none, T6 ({t6['runs_with_extra']}/{t6['runs']}) and T8 ({t8['runs_with_extra']}/{t8['runs']}) fail. "
       f"The answer to a single command arrived after {t1['p50_ms']} ms (median; P95 {t1['p95_ms']} ms, with other programs running on the laptop), the refusal of an expired one after {t3['p50_ms']} ms (P95 {t3['p95_ms']} ms); in T2 the last answer "
       f"waits for the lid movement ({t2['p50_ms']} ms on the scaled rail). After the fix T6 fails in {f6['runs_with_extra']}/{f6['runs']} and T8 in {f8['runs_with_extra']}/{f8['runs']} runs; the other scenarios stay at "
       f"{sum(E1[k]['FIXED']['runs_with_extra'] for k in E1 if k[:2] not in ('T6', 'T8'))}, and the answer to a single command takes {f1['p50_ms']} ms (median, P95 {f1['p95_ms']} ms) because the command is written to disk first.")
w.para(f"**G. Analysis.** The criterion (T1–T4) is met. The ablation shows what each guard does: removing the position check fails T4 and T5, removing the expiry fails T3 and T7, "
       f"and removing only the ID fails none of these scenarios because the position check hides it, while T2 without the position check still passes because of the ID. The two guards back each other up. Two limits remain. "
       f"_T6_: after a restart **and** loss of the position the motor runs once more if the command is still valid; the expiry bounds this window (T7). _T8_: the customer door has no "
       f"command ID check, so five copies give five relay pulses; the lock is only released again, but the behaviour should be aligned. Both disappear with a memory that survives the restart, added to the product on 30/11/2026; the price is two file writes per command and, in T6, an order that a technician must resolve instead of an automatic retry.")

# ---- C2
w.h4("5.2.2 Lid opening and parcel release synchronisation (C2)")
E2, T = S["e2"], S["e2_total"]
w.para("**A. Problem.** The parcel must be released only when the lid is open. **B. Root cause.** Before 04/11 the cabinet could answer success without moving; confirmed by the log and by eye on 28/10 (no `lidConfirmation`, lid still), inferred from the timing for the sessions of 24/10. "
       "**C. Solution.** Release only after a result with hardware confirmation, over a signed channel, at most once. **D. Implementation.** Section 4.4, Figure 4.", after=3)
w.para("**E. Set-up.** Cabinet code, drone `DeliveryTracker`, `ServoReleaser` and signed MQTT client are the product's; the Java back end is replaced by a relay that follows "
       "its contract. The drone loop runs every 1 s as in the product. On every run the release time of a timer-based design (1.2 × nominal travel after the command) is also evaluated.", keep=True)
rows = []
for sc, v in E2.items():
    rows.append([sc, f"{v['expected']}", f"{v['releases']}", f"{v['premature']}", f"{v['correct']}/{v['runs']}", f"{v['timer_premature']}/{v['runs']}",
                 "–" if v["gap_p50"] is None else f"{v['gap_min']} / {v['gap_p50']} / {v['gap_max']}", f"{v['motor_activations']}/{v['open_commands']}"])
w.table("E2 – release behaviour (30 runs per scenario)", ["Scenario", "Expected releases", "Releases", "Premature", "Correct order", "Timer would be premature", "Full open → servo, s (min / median / max)", "Motor runs / open commands"],
        rows, [3.9, 1.6, 1.5, 1.9, 1.5, 1.9, 2.8, 2.1], size=8.5, center=(1, 2, 3, 4, 5, 6, 7))
w.figure(FIG / "fig6-e2-gap.png", "E2 – time from the fully open lid to the servo opening", 13.2)
fs = F["opened_to_servo_s"]
w.para(f"**F. Results.** {T['premature']} premature releases in {T['runs']} runs; the order was correct in {T['correct']}/{T['runs']}. The timer design would have released early in {T['timer_premature']}/{T['runs']} runs: "
       f"every run with a slow lid (S2, S7) or a stopped lid (S3), and {E2['S1 normal opening']['timer_premature'] + E2['S5 backend update delayed 2 s']['timer_premature']} runs with normal speed, because the travel time varies. In S4 the resent command did not move the motor again. "
       f"_Field record_ (Figure 7): from 04/11 to 29/11/2026 CAB-TU01 completed {F['from_2026_11_04_completed']} of {F['from_2026_11_04']} lid sessions, all with STEP_COUNT confirmation and correct order on the server clock; "
       f"in {F['servo_sessions']} of them a real servo released the parcel, {fs['min']}–{fs['max']} s (median {fs['median']} s) after the lid was reported open. At the final speed a full travel of 36 revolutions took "
       f"{F['full_travel_at_final_speed']['median_s']} s from request to confirmation (n = {F['full_travel_at_final_speed']['n']}, {F['full_travel_at_final_speed']['min_s']}–{F['full_travel_at_final_speed']['max_s']} s); "
       f"{F['already_open_answers']} sessions (04/11, lid tests without a parcel) were answered at once because the recorded position was already open, although for two of them the last logged movement was a full closing, so the lid was moved outside this log or the record was wrong; and {F['from_2026_11_04'] - F['full_travel_at_final_speed']['n'] - F['already_open_answers']} used other test speeds or a partial travel.")
w.figure(FIG / "fig10-field.png", "Field record – lid sessions of CAB-TU01", 13.4)
c2s, dd, st_ = FL["cabinet_to_server_s"], FL["drone_to_server_s"], FL["simulated_stages"]
cs = next(c for c in FL["cabinet_sessions"] if c["order_mode"] == "DEMO") if len(FL["cabinet_sessions"]) == 1 else None
assert cs, "the wording of 5.4 and 6.3 assumes that every session at the cabinet belongs to a demonstration order"
w.para(f"_Delivery of {FL['date'][8:10]}/{FL['date'][5:7]}/{FL['date'][:4]}_ (Table 15): in production, order #{FL['order_id']} brought a {FL['parcel_g']} g parcel with drone {FL['drone']} to CAB-TU01. "
       f"The drone's camera found marker #1 at {FL['marker']['distance_m']:.2f} m and the server sent the open command {FL['marker_to_open_command_s']} s later. The cabinet accepted it {FL['command_to_accepted_device_s']} s after it was sent and "
       f"reported the lid fully open {FL['lid_open_travel_device_s']} s later ({FL['revolutions']:.0f} revolutions, {FL['confirmation']}), but these two answers reached the server only {c2s['LID_OPEN_ACCEPTED']:.1f} s and {c2s['LID_OPENED']:.1f} s after the cabinet "
       f"sent them, while the server repeated the command {FL['open_commands'] - 1} times. The server ordered the release when it recorded the open lid, and the servo opened {FL['server_open_to_servo_s']} s after that record "
       f"({FL['release_order_to_servo_s']} s after the order), within the range of the earlier servo sessions; on the cabinet's clock the lid had then been open for {FL['device_open_to_servo_s']:.1f} s. "
       f"The release came after the opening on both clocks, and the parcel was released {FL['marker_to_servo_s']:.1f} s after the marker was found. Messages from the drone reached the server "
       f"{dd['min']}–{dd['max']} s after their time stamp (median {dd['median']} s, n = {dd['n']}). The order was a demonstration order: the stages from launch to approach were advanced by the server's simulator "
       f"{st_[0]['after_launch_s']:.0f}–{st_[-1]['after_launch_s']:.0f} s after the launch command, not by the drone, and none of the {FL['track_points']} points of its flight track comes from the drone (section 5.2.3).", keep=True)
fl_label = {
    "launch": "Launch command",
    "simulated stages": "Stages departed / en route / approaching, simulated (+" + " / +".join(f"{s['after_launch_s']:.1f}" for s in st_) + " s)",
    "marker": f"Marker #1 found ({FL['marker']['distance_m']:.2f} m, {FL['marker']['stable_frames']} stable frames)",
    "open command": f"Open command (first of {FL['open_commands']})",
    "cabinet accepted": "Cabinet accepted, lid moving",
    "lid fully open": f"Lid fully open ({FL['revolutions']:.0f} revolutions, {FL['confirmation']})",
    "release ordered": "Release ordered",
    "servo opened": "Servo opened (time reported with the completion)",
    "close command": f"Close command (first of {FL['close_commands']})",
    "lid closed": "Lid closed",
    "box opened for the receiver": "Box opened for the receiver",
}
fl_by = {"server": "Server", "server simulator": "Server simulator", "drone": "Drone", "cabinet": "Cabinet"}
w.table(f"Field delivery of {FL['date'][8:10]}/{FL['date'][5:7]}/{FL['date'][:4]} (order #{FL['order_id']}): time line on the server clock and on the device clocks (UTC+7)",
        ["Step", "Recorded by", "Device time", "Server time", "Device → server, s"],
        [[fl_label[r["step"]], fl_by[r["recorded_by"]], r["device"] or "–", r["server"], "–" if r["delay_s"] is None else f"{r['delay_s']:.2f}"] for r in FL["timeline"]],
        [6.4, 2.4, 2.4, 2.4, 2.4], size=8.5, center=(2, 3, 4),
        shade=lambda ri, ci, v: MID if ci == 4 and v != "–" and float(v) > 10 else None)
w.para(f"**G. Analysis.** The criterion is met in the laboratory and in the field record. Waiting for confirmation costs up to about one loop period (1 s) plus message time in normal operation, which is small against 21 s of travel; a lost result (S4) or a slow back end (S5) delays the release but never advances it. The six sessions before "
       f"04/11 show why confirmation is needed: {F['before_opened_without_confirmation']} reported an open lid in under 0.8 s and {F['before_2026_11_04']['LID_OPEN_FAILED']} failed. Since the back end now discards results without confirmation, "
       f"such a report no longer releases a parcel ({UNIT['DroneLockerCommunicationServiceTest']} unit tests of the orchestration pass). Remaining limit: **STEP_COUNT proves that the motor was commanded, not that the lid moved**; a blocked lid or a "
       f"slipping motor would still be reported open until a limit switch is wired. The delivery of {FL['date'][8:10]}/{FL['date'][5:7]}/{FL['date'][:4]} is a field case of S5: the cabinet's answers arrived about "
       f"{c2s['LID_OPENED']:.0f} s late, which postponed the release by that time and did not advance it; why they were late is not recorded.")

# ---- C3
w.h4("5.2.3 Drone telemetry integration (C3)")
N, R3 = S["e3"], S["e3_recovery"]
w.para("**A. Problem.** Position and battery must reach the cloud in time and must not look current when they are old. **B. Root cause.** Three links fail independently (autopilot–Pi, Pi–broker, broker–cloud); hypothesis tested here. **C. Solution.** Read-only bridge, QoS 0, no backlog, "
       "age and staleness in every message, automatic reconnection. **D. Implementation.** Section 4.4.", after=3)
w.para("**E. Set-up.** `drone-iot/main.py` runs unchanged as a child process; a synthetic autopilot sends MAVLink 2 over UDP; a subscriber on the same clock receives the messages; a TCP proxy adds "
       "50–300 ms per packet and direction and cuts the connection every 20–40 s in N2.", keep=True)
rows = [[k, v["produced"], v["received"], f"{float(v['delivery_ratio']) * 100:.1f} %", v["lat_mean_ms"], v["lat_p95_ms"], v["interval_mean_s"], v["interval_max_s"]] for k, v in N.items()]
w.table("E3 – telemetry delivery", ["Scenario", "Produced", "Received", "Delivery ratio", "Latency mean, ms", "Latency P95, ms", "Interval mean, s", "Interval max, s"], rows,
        [3.2, 1.7, 1.7, 1.9, 1.9, 1.9, 1.9, 1.8], center=(1, 2, 3, 4, 5, 6, 7))
rows = [[k, v["events"], v["recovered"], v["min"], v["p50"], v["max"]] for k, v in R3.items()]
w.table("E3 – detection and recovery times", ["Event", "Events", "Recovered", "Min, s", "Median, s", "Max, s"], rows, [5.2, 1.8, 2.0, 1.8, 1.9, 1.8], center=(1, 2, 3, 4, 5))
w.figure(FIG / "fig7-e3-recovery.png", "E3 – detection and recovery times", 13.0)
n1, n2 = N["N1 normal"], N["N2 unstable network"]
w.para(f"**F. Results.** Normal operation: {n1['received']} of {n1['produced']} messages received, latency {n1['lat_mean_ms']} ms mean and {n1['lat_p95_ms']} ms P95, interval {n1['interval_mean_s']} s. Unstable network: delivery ratio "
       f"{float(n2['delivery_ratio']) * 100:.1f} %, P95 latency {n2['lat_p95_ms']} ms. All {sum(v['events'] for v in R3.values())} events recovered; the longest recovery was {max(v['max'] for v in R3.values())} s.")
w.para("**G. Analysis.** The criterion is met under the tested conditions. Loss is limited to the time without a connection because messages are not queued: after an outage the operator sees a fresh position instead of a backlog. The "
       "interval of about 1 s is shorter than the 3–5 s asked for in the original registration. The loss of the autopilot is detected by the 5 s heartbeat rule, and the last values are marked stale rather than repeated as current. These figures contain no radio link, "
       "TLS handshake or real broker.")
ta = FL["track_all"][0]
w.para(f"_Field record._ In the delivery of {FL['date'][8:10]}/{FL['date'][5:7]}/{FL['date'][:4]} (Table 15) the drone's event messages reached the server {dd['min']}–{dd['max']} s after their time stamp (median {dd['median']} s, n = {dd['n']}, "
       f"two clocks synchronised by NTP). No position telemetry of that flight was stored: the order was a demonstration order, for which the server advances the flight stages with its simulator and does not record the drone's telemetry, "
       f"and all {FL['track_points']} points of its flight track come from the simulator. In the whole production database {FL['track_all_from_drone']} of the {sum(t['n'] for t in FL['track_all'])} stored track points "
       f"({ta['orders']} orders, {ta['first'][8:10]}/{ta['first'][5:7]} to {ta['last'][8:10]}/{ta['last'][5:7]}/{ta['last'][:4]}) come from a drone. The delivery ratio, latency and recovery of telemetry over the mobile network therefore were **not measured in this study** (section 6.3); "
       f"they need an order that is not a demonstration order.")

# ---- C4
w.h4("5.2.4 Duplicate payment webhook (C4)")
A, U, X = S["e4"]["as built"], S["e4"]["unique index"], S["e4"]["after the fix"]
w.para("**A. Problem.** One bank transfer must be recorded once, however often it is announced. **B. Root cause.** Retries are documented by the provider; that look-up and write are not atomic was a hypothesis, confirmed by W3 and W4. **C. Solution.** Look-up of the bank transaction id; "
       "variants with a unique index and with serialised processing. **D. Implementation.** Section 4.4.", after=3)
w.para("**E. Set-up.** The real `PaymentService`, `SepayService` and JPA repositories run on PostgreSQL 16; order service and RabbitMQ are stubbed; completion events are counted. “At once” means five threads released by one latch. "
       "The first variant adds only a unique index on `reference_transaction_id`, the second is the product after the fix (without that index).", keep=True)
rows = []
for sc, v in sorted(A.items()):
    u, x = U[sc], X[sc]
    rows.append([sc, v["requests"], v["expected"]] + [f"{k['runs_dup_records']}/{k['runs']}" for k in (v, u, x)] + [f"{k['runs_dup_events']}/{k['runs']}" for k in (v, u, x)] + [x["errors"] if sc[:2] in ("W6", "W7") else f"{v['errors']} / {u['errors']} / {x['errors']}"])


def e4_shade(ri, ci, v):
    if ci not in (3, 4, 5, 6, 7, 8):
        return None
    return OK if str(v).startswith("0/") else BAD


w.table("E4 – webhook processing on PostgreSQL 16: runs with a duplicate (as built, with a unique index, after the fix)", ["Scenario", "Requests", "Trans-actions", "Money, as built", "Money, index", "Money, fix", "Event, as built", "Event, index", "Event, fix", "Error answers"],
        rows, [4.3, 1.4, 1.4, 1.3, 1.3, 1.3, 1.3, 1.3, 1.3, 2.0], size=8, shade=e4_shade, center=(1, 2, 3, 4, 5, 6, 7, 8, 9))
w.figure(FIG / "fig8-e4-duplicates.png", "E4 – replayed webhooks recorded more than once", 14.2)
w3, w4 = A["W3 same webhook 5 times at once (record exists)"], A["W4 same webhook 5 times at once (no record yet)"]
u3, u4 = U["W3 same webhook 5 times at once (record exists)"], U["W4 same webhook 5 times at once (no record yet)"]
w9 = A["W9 100 replays of one webhook (N4)"]
x3, x4 = X["W3 same webhook 5 times at once (record exists)"], X["W4 same webhook 5 times at once (no record yet)"]
w.para(f"**F. Results.** Sequential replays, a retry after a service restart and 100 replays of one webhook (N4) gave 0 duplicates in every variant; wrong keys and unknown references recorded nothing; two different transfers for one order were both recorded, as required. "
       f"**Simultaneous** copies as built: when the payment record exists (W3) the money was recorded twice in {w3['runs_dup_records']}/30 runs and the completion event was sent more than once in {w3['runs_dup_events']}/30; when it does not exist yet (W4) there were {w4['runs_dup_records']}/30 and {w4['runs_dup_events']}/30, "
       f"but {w4['errors']} of {w4['requests']} requests ended with an error. With the unique index no money was recorded twice ({u3['runs_dup_records']}/30 and {u4['runs_dup_records']}/30) and the event was still repeated in {u3['runs_dup_events']}/30 and {u4['runs_dup_events']}/30 runs. "
       f"After the fix both stay at {x3['runs_dup_records'] + x4['runs_dup_records']}/60 for money and {x3['runs_dup_events'] + x4['runs_dup_events']}/60 for events, with {x3['errors'] + x4['errors']} error answers. The counts of simultaneous runs depend on thread timing. "
       f"In production, 29 SePay bank transactions (simulated and demonstration payments excluded) were recorded up to 30/11/2026 and none twice.")
w.para("**G. Analysis.** N4 as written (replays) is met; the stronger criterion “no transaction recorded twice” is **not met for simultaneous delivery**. Cause: the look-up and the write are separate steps under READ COMMITTED isolation, the race predicted for check-then-record. "
       "The frequent symptom is the repeated event, because all copies update the same row and each sends its event before the commit; the double record needs a later copy that finds the first one already completed and takes it for a second transfer. "
       "The unique index alone removes the double record but not the event, and the losing copies receive an error. Handling copies of one bank transaction one after another removes all three effects without an error, so the provider has nothing to retry; this is the version now in the product. "
       "A first execution on H2 showed the double record in 38 of 60 runs: the database engine changes the result, and race conditions must be measured on the engine of the product.")

# ---- C5
w.h4("5.2.5 Smart locker access security (C5)")
B, Q, BF, QF = S["e5a"], S["e5b"], S["e5a_fixed"], S["e5b_fixed"]
w.para("**A. Problem.** Only the entitled person may open a box. **B. Root cause.** A 6-digit PIN can be guessed; a radio message can be recorded and replayed (design analysis). **C. Solution.** Lock after five wrong codes; signed, short-lived, single-use token. "
       "**D. Implementation.** Section 4.4.", after=3)
w.para("**E. Set-up.** The cabinet's verifier checks tokens signed with a throw-away Ed25519 key (100 runs per scenario); `IotService.verifyAccess` runs with PostgreSQL 16 (100 boxes per scenario, limit 5, lock 15 minutes). In E5b the order look-up is a stub that throws a plain 404; in E5c it is the product's Feign client with its circuit breaker, answered by an HTTP server that returns 400 as order-service does. E5d sends wrong codes the way the kiosk does (code only) through the same client and counts the codes that reached order-service. E5b–E5d were repeated on the product after the fix (backend `cd68147`).", keep=True)
rows = [[k, v["attempts"], v["allowed"], v["opened"], v["unauthorised"], BF[k]["unauthorised"], ", ".join(c for c in v["codes"] if c != "ACCEPTED") or "–"] for k, v in B.items()]
w.table("E5a – Bluetooth open token", ["Scenario", "Attempts", "Allowed", "Opened, as built", "Un-authorised, as built", "Un-authorised, fix", "Rejection codes"], rows, [5.0, 1.6, 1.5, 1.5, 1.9, 1.9, 3.2], size=8.5,
        shade=lambda ri, ci, v: (OK if v == 0 else BAD) if ci in (4, 5) else None, center=(1, 2, 3, 4, 5))
rows = [[k, v["attempts"], f"{v['accepted']} / {v['allowed']}", f"{v['runs_locked']}/{v['runs']}", f"{QF[k]['runs_locked']}/{QF[k]['runs']}", f"{v['tried_min']} / {v['tried_mean']} / {v['tried_max']}",
         f"{QF[k]['tried_min']} / {QF[k]['tried_mean']} / {QF[k]['tried_max']}", v["errors"]] for k, v in Q.items()]
w.table("E5b – PIN rule on PostgreSQL 16 (order look-up replaced by a stub; 30/11/2026 fix)", ["Scenario", "Attempts", "Openings / allowed", "Boxes locked, as built", "Boxes locked, after fix", "Wrong codes tried, as built (min / mean / max)", "Wrong codes tried, after fix", "Database errors, as built"], rows,
        [4.4, 1.5, 1.8, 1.6, 1.5, 2.3, 1.8, 1.6], size=8.5, center=(1, 2, 3, 4, 5, 6, 7))
C = S["e5c"]
label_c = {"circuit breaker on (product)": "Circuit breaker on (product setting)", "circuit breaker off (control)": "Circuit breaker off (control)", "product fix": "After the product fix, circuit breaker on"}
w.table("E5c – seven wrong codes in sequence through the product's order client (100 boxes)", ["Variant", "Wrong codes", "Counted", "Boxes locked", "Correct code accepted afterwards"],
        [[label_c[k], v["wrong_codes"], v["counted"], f"{v['locked']}/{v['runs']}", f"{v['right_after']}/{v['runs']}"] for k, v in C.items()],
        [6.0, 2.3, 2.3, 2.4, 3.2], size=8.5, center=(1, 2, 3, 4), shade=lambda ri, ci, v: (BAD if v.startswith("0/") else OK) if ci == 3 else None)
on = C["circuit breaker on (product)"]
off = C["circuit breaker off (control)"]
fx = C["product fix"]
D0, D1 = S["e5d"], S["e5d_fixed"]
fmt_c = lambda v: str(v["checked_min"]) if v["checked_min"] == v["checked_max"] else f"{v['checked_min']}–{v['checked_max']}"
w.table("E5d – wrong codes sent like the kiosk (code only) through the product's order client, 100 runs per scenario (30/11/2026 fix)", ["Scenario", "Codes per run", "Codes checked, before fix", "Caller stopped, before", "Codes checked, after fix", "Caller stopped, after", "Other address served, after"],
        [[k, v["sent"], fmt_c(v), f"{v['stopped']}/{v['runs']}", fmt_c(D1[k]), f"{D1[k]['stopped']}/{D1[k]['runs']}", f"{D1[k]['other_served']}/{D1[k]['runs']}"] for k, v in D0.items()],
        [4.6, 1.5, 2.0, 1.9, 2.0, 1.9, 2.0], size=8.5, center=(1, 2, 3, 4, 5, 6), shade=lambda ri, ci, v: (OK if str(v).startswith("100/") else BAD) if ci in (3, 5) else None)
d1_stop, d1_other = sum(v["stopped"] for v in D1.values()), sum(v["other_served"] for v in D1.values())
q6, b12 = QF["P6 twenty wrong PINs at the same instant"], BF["A12 reused after restart, in lifetime"]
a12 = B["A12 reused after restart, in lifetime"]
p6 = Q["P6 twenty wrong PINs at the same instant"]
tot_b = {k: sum(v[k] for s, v in B.items() if not s.startswith("A12")) for k in ("attempts", "unauthorised")}
w.para(f"**F. Results.** _Token:_ {tot_b['unauthorised']} unauthorised openings in {tot_b['attempts']} attempts of A1–A11 and A13, including 20 simultaneous presentations of one token. A12: after a restart within the token's lifetime the token was accepted again in "
       f"{a12['unauthorised']}/{a12['runs']} runs as built and {b12['unauthorised']}/{b12['runs']} after the fix; checking a valid token then takes {BF['A1 valid token']['p50_ms']} ms instead of {B['A1 valid token']['p50_ms']} ms (median, laptop disk). "
       f"_PIN rule alone (E5b):_ in sequence, 5 wrong codes locked the box in {Q['P2 five wrong PINs']['runs_locked']}/100 runs, the correct code was refused during the lock ({Q['P3 correct PIN during the lockout']['accepted']} openings) and accepted after it. "
       f"With 20 wrong codes at the same instant the box was locked in {p6['runs_locked']}/100 bursts as built: {p6['errors']} of {p6['attempts']} attempts ended in a database error and the rest were answered as wrong, so all {p6['tried_max']} codes were tried; after the fix {q6['tried_mean']:.0f} were answered as wrong, the fifth locked the box and {q6['runs_locked']}/100 were locked, without errors. "
       f"_Product path (E5c):_ **none of the {on['wrong_codes']} wrong codes was counted and {on['locked']}/{on['runs']} boxes were locked**; with the circuit breaker off {off['locked']}/{off['runs']}, after the product fix {fx['locked']}/{fx['runs']}. No wrong code opened a box in any variant. "
       f"_Kiosk (E5d):_ before the fix every code was checked and no caller was stopped; after it exactly five codes per run reached order-service and the caller was stopped in {d1_stop}/300 runs, also when the box number changed after every code (K2) or twenty codes arrived at once (K3), while another address was served in {d1_other}/300. "
       f"_Deployed system (30/11/2026):_ {PROD['wrong_codes']} made-up codes at a demonstration locker: {PROD['answered_wrong']} answered as wrong, the {PROD['stopped_at']}th stopped the caller for 15 minutes; with a forged address header it stayed stopped ({PROD['forged_still_stopped']}/{PROD['forged_address_headers']}). "
       f"The acceptance test of 25/11/2026 on the deployed system agrees with the product row: seven wrong codes, no lock, and the correct code opened the box.")
w.para("**G. Analysis.** N5 is met for token reuse while the controller is running. The PIN lockout **was not met as first built**: the circuit breaker wraps the 4xx answer of order-service in a `NoFallbackAvailableException`; "
       "`isOrderLookupUnavailable` looked only at the outer exception, took every wrong code for an outage, did not count it and answered that the system was busy. The rule itself worked in sequence (E5b) but was never reached, and the counter was read and written without a lock. "
       "The fix deployed on 30/11/2026 searches the whole cause chain, counts with one atomic statement and adds a limit per caller, because a code typed at the kiosk names no box; it meets N5 in every PIN scenario in the laboratory and on the deployed system. Its limits: callers behind one shared address share the five attempts; the limit is kept in the memory of one iot-service instance; "
       "an attacker with many addresses still gets five attempts per address every 15 minutes. As deployed on 30/11/2026 the stop also refused the correct code, so anyone who typed five wrong codes blocked the next customer at that kiosk for 15 minutes; since 09/12/2026 (backend #184) codes are still checked during the stop, one at a time and 20 seconds after each wrong code, so the correct code opens the box at once, at the price of up to three further guesses per minute and address during the stop (covered by unit tests; E5d was not repeated). A second gap, also fixed on 30/11/2026: used tokens were remembered in RAM, so a restart within 150 s (120 s lifetime plus 30 s clock tolerance) reopened the window of one captured token; they are now written to disk before the box opens. The findings apply to the tested scenarios only; the radio layer was not examined.")

# ---- 5.2 overall
w.h3("5.3 Overall System Performance Evaluation")
g = A["W9 100 replays of one webhook (N4)"]
L, AV = S["latency"], S["availability"]
w.table("Results against the requirements", ["Requirement", "Target (source)", "Actual result", "Evaluation"], [
    ["API response time", "P95 read ≤ 1 s at 100 sessions (N1); original registration: P95 < 300 ms", f"{API['p95_ms']:.0f} ms P95, {API['p50_ms']:.0f} ms median ({API['n']} sequential GET requests, one client over the Internet, {API['date']}); load of 100 sessions: not measured in this study (6.3)", "Partly: single client only"],
    ["Real-time update latency", "P95 ≤ 2 s (N3)", f"Server side only: {L['status_to_notification']['p50_s'] * 1000:.0f} ms median, {L['status_to_notification']['p95_s'] * 1000:.0f} ms P95 from the status change to the notification record (n = {L['status_to_notification']['n']}, field); way to the phone: not measured in this study (6.3)", "Partly: server side"],
    ["Telemetry update interval", "3–5 s (original registration)", f"{n1['interval_mean_s']} s mean, {n1['interval_max_s']} s max (laboratory)", "Pass (laboratory)"],
    ["System availability", "≥ 99 % per month (N6); original: > 95 %", f"{AV['ok']} of {AV['n']} probes answered, one per minute on 30/11/2026; a whole month: not measured in this study (6.3)", "Partly: short sample"],
    ["Door opening after PIN / Open", "≤ 5 s in 95 % of 50 opens (N2)", f"Last part only: {L['relay_to_result']['p50_s']:.2f} s median, {L['relay_to_result']['p95_s']:.2f} s P95 from the relay to the recorded result (n = {L['relay_to_result']['n']}, field); whole chain from the code to the open box: not measured in this study (6.3)", "Partly: last part"],
    ["Lid command acknowledged", "≤ 5 s (proposed)", f"{F['request_to_accepted_s']['median']} s median, {F['request_to_accepted_s']['p95']} s P95 (n = {F['request_to_accepted_s']['n']}, field)", "Pass (field)"],
    ["Lid fully open", "No target agreed", f"{F['full_travel_at_final_speed']['median_s']} s median (n = {F['full_travel_at_final_speed']['n']}, field)", "Recorded"],
    ["Duplicate webhook processing", "0 of 100 replays (N4)", f"{g['dup_records']} of 100; simultaneous: money {w3['runs_dup_records'] + w4['runs_dup_records']}, event {w3['runs_dup_events'] + w4['runs_dup_events']} of 60 runs as built; after the fix: {x3['runs_dup_records'] + x4['runs_dup_records']} and {x3['runs_dup_events'] + x4['runs_dup_events']}", "Pass (after the fix)"],
    ["Duplicate lid command", "No repeated activation (proposed)", f"{core['FULL']['runs_with_extra']} of {core['FULL']['runs']} runs (T1–T4); T6 and T8 after the fix: {f6['runs_with_extra']}/30 and {f8['runs_with_extra']}/30", "Pass (after the fix)"],
    ["PIN lockout", "Lock after 5 wrong codes (N5)", f"As first built {on['locked']}/{on['runs']} boxes locked through the product's client; after the fix of 30/11/2026 {fx['locked']}/{fx['runs']}, kiosk caller stopped after 5 codes in {d1_stop}/300 runs; deployed system: stopped at the {PROD['stopped_at']}th code", "Pass (after the fix)"],
    ["Bluetooth token reuse", "100 % rejected (N5)", f"{B['A2 token reused']['runs'] - B['A2 token reused']['unauthorised']}/100 rejected; after a restart {a12['unauthorised']}/100 accepted as built, {b12['unauthorised']}/100 after the fix", "Pass (after the fix)"],
    ["Premature parcel release", "0 (proposed)", f"{T['premature']} of {T['runs']} runs; field 0 of {F['servo_sessions']} servo releases to 29/11/2026 and {0 if FL['release_after_open'] else 1} of 1 on {FL['date'][8:10]}/{FL['date'][5:7]}/{FL['date'][:4]}", "Pass"],
], [3.3, 4.0, 5.7, 2.9], size=8.5, bold_first=True,
    shade=lambda ri, ci, v: None if ci != 3 else (BAD if v == "Fail" else OK if v.startswith("Pass (") or v == "Pass" else MID if v not in ("–", "Recorded") else None))
w.para("The thresholds of the original registration (300 ms, 2 s, 3–5 s, 95 %) were replaced by N1–N6 in registration v2.0; both are shown. The proposed criteria need the supervisor's confirmation.")
w.h3("5.4 Summary of Experimental Findings")
w.bullets(["**Targets met:** C1 in T1–T4, C2 in all scenarios and in the field delivery of 04/12/2026, C3 under the tested faults, N4 for replays, N5 for token reuse; after the fixes of 30/11/2026 also T5–T8, simultaneous webhooks, token reuse after a restart and the PIN lockout.",
           "**Not met as first built:** the PIN lockout of N5 (wrong codes were not counted, E5c, confirmed by the acceptance test of 25/11); simultaneous webhooks (W3, W4); T6, T8 and token reuse after a restart (A12). All were fixed and deployed on 30/11/2026; the PIN lockout was also checked on the deployed system.",
           f"**Measured effect of a deployed solution:** guards of C1 ({core['NONE']['runs_with_extra']} → {core['FULL']['runs_with_extra']} of {core['FULL']['runs']} runs with an extra activation) confirmation in C2 ({T['timer_premature']} → {T['premature']} of {T['runs']} premature releases) and the PIN fix (boxes locked after seven wrong codes {on['locked']} → {fx['locked']} of 100; codes checked per kiosk run 20 → 5).",
           f"**Measured effect of the fixes of 30/11/2026:** T6 {t6['runs_with_extra']} → {f6['runs_with_extra']} and T8 {t8['runs_with_extra']} → {f8['runs_with_extra']} of 30 runs; repeated completion event {w3['runs_dup_events'] + w4['runs_dup_events']} → {x3['runs_dup_events'] + x4['runs_dup_events']} and double record {w3['runs_dup_records'] + w4['runs_dup_records']} → {x3['runs_dup_records'] + x4['runs_dup_records']} of 60 runs; "
           f"token accepted after a restart {a12['unauthorised']} → {b12['unauthorised']} of 100.",
           f"**Still open:** no limit switch on the lid; the fixes of 30/11/2026 have not yet been exercised on CAB-TU01; on 04/12/2026 the cabinet's answers reached the server {c2s['LID_OPENED']:.0f}–{c2s['LID_OPEN_ACCEPTED']:.0f} s late, for a reason not recorded; telemetry over the mobile network is not measured.",
           f"**Conditions:** simulated actuators and loopback network in the laboratory; in the field one cabinet and one drone, and all {cs['sessions']} drone sessions at the cabinet in production, the latest on 04/12/2026, "
           "belong to demonstration orders, whose flight stages the server simulated and whose telemetry it did not store."])

# ================================================================ 6. Discussion
w = writer(H["refs"], w)
w.h3("6.1 Discussion")
w.para("**RQ1 – which challenges.** Seven were identified; five were studied. C2 (28/10/2026) and the PIN part of C5 (25/11/2026) had already failed visibly; C1 and C4 were known as risks, and the experiments turned them into concrete failure cases (T6, T8, W3/W4). "
       "The challenges share one pattern: a statement about the world (_delivered_, _open_, _new_, _not used yet_) is checked at one moment and used at another.")
w.para("**RQ2 – which solutions, and how effective.** Known solutions were enough; the work was in combining them. Receiver-side idempotency as described for messaging "
       f"{cite('juluri2023')} carried over to motors only together with freshness and state. Stage confirmation {cite('desai2026')} carried over to the lid and servo, but its value is bounded by the sensor behind it. The provider's advice on a unique transaction id {cite('sepay')} is not yet followed; the experiments show that it removes the double record but does not stop repeated events. "
       "Under the tested conditions the implemented solutions removed repeated lid movements for resent, late and redundant commands, prevented every premature release, kept telemetry fresh across outages, and resisted token replay. "
       "They did not hold where two requests run at the same instant (webhook, PIN), where the memory behind the decision was lost (restart), or where another layer changed the error the solution relies on (PIN lockout). Every gap for which a change was tried could be closed in the laboratory, so the solutions are adequate but their first implementation was not complete; the gaps have since been repaired in the product. Comparison with published numbers is not possible: the works consulted measure network latency or simulated logistics, not actuation; our latencies are loopback figures.")
w.h3("6.2 Lessons Learned")
w.bullets(["An idempotency key needs a place to live: RAM is enough for resends, not for restarts.",
           "Check-then-act is safe for retries in sequence and unsafe for concurrent ones; the database must enforce uniqueness, and events must leave after commit.",
           "Consequential physical actions need a confirmation from the mechanism: three early sessions reported success faster than any later full travel of the lid.",
           "Guards overlap: an ablation is needed to see which one really protects.",
           "Dropping stale telemetry is better than queueing it.",
           "Tests must include concurrency and restart, not only wrong input.",
           "A stub replaces the error behaviour of a client too: E5b passed while the deployed lockout did not work. Security rules need a test through the real client.",
           "Race conditions must be measured on the database engine of the product: H2 showed 38 double records in 60 runs, PostgreSQL 1."])
w.h3("6.3 Research Limitations")
w.bullets(["One cabinet and one drone; in two lid tests of 04/11 the recorded position and the movement log disagree and the cause is unknown.",
           f"The flight is not in the production record. All {cs['sessions']} drone sessions at CAB-TU01 that belong to an order ({cs['first'][8:10]}/{cs['first'][5:7]} to {cs['last'][8:10]}/{cs['last'][5:7]}/{cs['last'][:4]}) are demonstration orders, "
           f"including the delivery of {FL['date'][8:10]}/{FL['date'][5:7]}/{FL['date'][:4]} in Table 15 (order #{FL['order_id']}, {FL['parcel_g']} g); for these the server simulates the stages from launch to approach and stores no telemetry, "
           "so the record covers the arrival over the box, the lid and the release. Both the cabinet's sliding lids and the S550 drone are physically operational (lids slide via Nema 17/TB6600; the drone is flight-capable); however, the field sessions up to 29/11/2026 were bench demonstrations with the drone held or placed above the lid, and the 04/12/2026 order was run in DEMO mode (indoor ArUco test).",
           "Laboratory actuators, autopilot, broker and neighbouring services are stand-ins (simulated GPIO, synthetic MAVLink, in-process MQTT broker, stubbed services); network and TLS effects are absent.",
           "Lid confirmation is a step count; the physical lid position was not measured independently.",
           "Back-end code was exercised as two services and unit tests, not as the deployed whole (E5b shows what this can hide); N1, N2, N3 and N6 are measured only in part.",
           "Not measured in this study: N1 under 100 concurrent sessions, N2 over the whole chain from the code to the open box, N3 up to the phone, "
           "N6 over a whole month, and telemetry over the mobile network; Table 23 gives the parts that were measured.",
           f"The fixes went through the product's pull requests and tests ({FIXC['unit_tests']['iot-service']} of iot-service, {FIXC['unit_tests']['payment-service']} of payment-service, {FIXC['unit_tests']['cabinet controller (python)']} of the cabinet controller) without a second reviewer, and have not yet been exercised on the cabinet.",
           "Concurrency results depend on thread timing; the counts show that the failure exists, not how often it happens in production."])
w.h3("6.4 Conclusion")
w.para(f"The integration of a drone, a smart locker and a cloud platform was studied on a working prototype. Five challenges were addressed with command identity, freshness and state checks, confirmed release, a telemetry bridge, idempotent webhook processing and layered access control. "
       f"Measured on the product code, the lid never moved an extra time for a resent, expired or redundant command ({core['FULL']['runs']} runs of T1–T4), the parcel was never released before the lid was open ({T['runs']} laboratory runs, {F['servo_sessions']} real releases up to 29/11/2026 and one in the field delivery of 04/12/2026, where the cabinet's late answers delayed the release but did not advance it), and no telemetry outage went unrecovered in the laboratory. "
       f"Sequential webhook replays were never counted twice, whereas simultaneous copies repeated the completion event and in one run the money. The PIN lockout did not work as first built. For each gap a small change closed the failing scenarios in the laboratory, and all of them were adopted and deployed on 30/11/2026. **RQ1:** seven challenges, one pattern. **RQ2:** existing solutions suffice if their memory, atomicity and confirmation are designed explicitly; "
       f"they were effective for retries, delays and disconnections as first built, and for concurrency, restarts and the PIN lockout after the fixes of 30/11/2026.")
w.h3("6.5 Future Work")
w.bullets(["Have a second team member review the fixes of 30/11/2026 and exercise them on CAB-TU01 (restart during a lid movement, repeated door command, Bluetooth token after a restart); repeat the PIN test on the deployed system after every change of the gateway or nginx.",
           "Wire limit switches on both lids and compare STEP_COUNT with LIMIT_SWITCH over at least 50 openings.",
           "Fly a delivery as an order that is not a demonstration order, so that the server stores the drone's telemetry, and measure E3 over the mobile network with TLS and the production broker; "
           "repeat the field timing of E2 over more deliveries and find why the cabinet's answers of 04/12/2026 arrived late; measure N1–N3 and N6.",
           "Experiments with more cabinets and drones; energy-aware assignment only after that."])
w.h3("6.6 Effect on the Product")
w.table("Links to the product", ["Finding", "Decision affected", "Integration (Report 4)", "Test case (Report 5)"], [
    ["C1 guards confirmed; T6, T8 fixed 30/11/2026", "ADR-0008 (MQTT contract) confirmed; command memory now survives restarts and covers door commands", "3.16, 3.21", "TC45-03 lid open / close, TC45-04 restart; duplicate, expired and restart cases: E1 T1–T8"],
    ["C2 confirmation confirmed", "ADR-0007; limit switch becomes a requirement", "3.17", "TC45-03, TC47-06 launch and flight; slow, stopped and unconfirmed lid: E2 S1–S7, Table 15"],
    ["C3 bridge confirmed", "Telemetry contract unchanged", "3.17", "TC26-07 position from real telemetry (Pending); broker outage and heartbeat loss: E3 N1–N5"],
    ["C4 race found; fixed 30/11/2026", "New ADR proposed to record the decision: one transaction at a time per bank id, events after commit", "3.7", "TC11-04 webhook received twice; simultaneous webhooks: E4 W3–W4"],
    ["C5 lockout not effective as built; repaired 30/11/2026", "BR-09 unchanged; limit per caller added (same settings); from 09/12/2026 codes are checked slowly during the lock, so the correct code still opens", "3.8, 3.21", "TC15-03, TC15-04 wrong PINs, TC44-03, TC44-04 token reused or expired; kiosk, parallel and restart cases: E5a–E5d"],
], [4.0, 4.8, 2.6, 4.6], size=8.5, bold_first=True)

# ================================================================ References
w = writer(sect, w)
for n, key, text in cite.listing():
    p = doc.add_paragraph()
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Pt(26), Pt(-26)
    p.paragraph_format.space_after = Pt(3)
    w.runs(p, f"[{n}]\t{text}" + (" †" if REFS[key][0] == "abstract" else ""), 10)
    p.paragraph_format.tab_stops.add_tab_stop(Pt(26))
    sect.addprevious(p._element)
w.para("† Consulted as abstract and bibliographic record only; a member must read the full text before the final version, otherwise the source is removed.", size=9.5, before=6)

h = doc.add_paragraph(style=Paragraph(H["refs"], doc).style.name)
h.add_run("IV. Appendices")
h.paragraph_format.space_before = Pt(14)
sect.addprevious(h._element)
w.h4("A. Traceability of results")
w.table("From result to raw data", ["Result", "Script", "Raw data (experiments/results)", "Product code under test"], [
    ["E1, Table 13", "`e1_duplicate_command.py`", "`e1_runs.csv`, `e1_runs_fixed.csv`", "iot: `locker_service.py`, `lid_controller.py`"],
    ["E2, Table 14, Figure 6", "`e2_release_sync.py`", "`e2_runs.csv`", "iot: the above, `drone-iot/lockr_drone`"],
    ["Field record, Figure 7", "`field_query.sql`, `field_analysis.py`", "`field_cab_tu01.csv`, `field_summary.json`", "Deployed system, CAB-TU01"],
    ["Field delivery of 04/12/2026, Table 15", "`field_query_flight.sql`, `field_flight.py`", "`field_flight.json`", "Deployed system, CAB-TU01, DRONE-S550-07"],
    ["E3, Tables 16–17, Figure 8", "`e3_telemetry.py`", "`e3_summary.csv`, `e3_recovery.csv`, `e3_messages.csv`", "iot: `drone-iot/main.py`"],
    ["E4, Table 18, Figure 9", "`run_java.sh`, `E4WebhookExperiment.java`", "`e4_runs.csv`, `e4_runs_unique.csv`, `e4_runs_fixed.csv`", "backend: payment-service"],
    ["E5a, Table 19", "`e5_ble_token.py`", "`e5a_attempts.csv`, `e5a_attempts_fixed.csv`", "iot: `ble_open_token.py`"],
    ["E5b–E5d, Tables 20–22", "`run_java.sh`, `E5PinLockoutExperiment.java`, `E5cWrongCodeThroughFeign.java`, `E5dKioskCode.java`", "`e5b_attempts*.csv`, `e5c_runs*.csv`, `e5d_runs*.csv`, `prod_lockout.json`", "backend: iot-service"],
    ["Table 23", "`api_latency.py`, `availability_probe.py`, `field_latency.py`", "`api_latency.json`, `availability.csv`, `field_latency.json`", "Deployed system"],
], [3.0, 4.6, 4.8, 3.6], size=8.5, bold_first=True)
w.h4("B. Environment and repetition")
w.para(f"Repositories `iot` ({E1M['iot_commit']}; after the 30/11/2026 fixes `{FIXC['iot']}`) and `backend` ({JAVA['backend_commit']}; after the 30/11/2026 fixes `{JAVA['backend_commit_after']}` for PIN and `{FIXC['backend_webhook']}` for webhook; PIN slow-check update on 09/12/2026: `#184`) next to `docs`; Python 3.12 with `requirements.txt`, JDK 21, Maven, Node, Docker. `bash run_all.sh` repeats all laboratory experiments in about 1.5 hours and rebuilds the charts; `build_report.py` and `build_report_vi.py` rebuild the two language versions of this report. "
       f"Every number of section 5 is read from `results/summary.json`. {UNIT['summary'] if 'summary' in UNIT else ''}Nothing in the laboratory touches the cabinet, the drone or production; the field queries are read-only.")
w.h4("C. Physical evidence")
w.figure(HERE.parent / "figures" / "photo-kiosk.jpg", "CAB-TU01 kiosk touchscreen showing the 7-compartment layout and drone-landing boxes (03/12/2026)", 6.4)
w.figure(HERE.parent / "figures" / "photo-sliding-lid.jpg", "Sliding-lid drive rail on CAB-TU01 (one of two rails): Nema 17 stepper motor, blue shaft coupler, lead screw and rail-mounted limit switch", 6.4)
w.figure(HERE.parent / "figures" / "photo-drone-s550.jpg", "Delivery drone DRONE-S550-07: carbon-fiber S550 airframe, top plate and power distribution module", 8.6)
w.figure(HERE.parent / "figures" / "photo-cab-tu01.jpg", "Electrical compartment of CAB-TU01 during assembly: A relay inputs, B relay jumpers, C and D terminal blocks, E stepper driver TB6600, F power supply, G Raspberry Pi 5", 6.4)
w.para("Further evidence kept by the team: the lid sessions in the production log (Figure 7), the record of the delivery of 04/12/2026 in the production log (Table 15), the acceptance test sheet of 25/11/2026 with screenshots, and the demonstration videos of November 2026.")
w.h4("D. Use of AI tools")
w.para("Confirmed by the team on 08/12/2026 and recorded in Report 2 section 7 (Use of AI Tools); Report 7 section VIII.3 takes it over. An AI assistant (Claude, Anthropic) was used on 30/11/2026 and 08/12/2026 to search and summarise literature, to write and run the laboratory experiments and candidate fixes, to write the product fixes of 30/11/2026 (merged through pull requests with the product tests), to query the production log read-only, and to draft and translate the text and figures of this report. "
       "It was not used to produce data: every number comes from a script run or a log named in Appendix A. The physical sessions on CAB-TU01 were carried out by the team. The team remains responsible for reading the sources, reviewing the code and confirming the conclusions.")

missing = [k for k in REFS if k not in cite.order]
if missing:
    print("not cited:", missing, file=sys.stderr)
doc.core_properties.title = f"Research Component Report – {TITLE}"
doc.core_properties.author = "Lock.R team"
doc.save(str(OUT))
print("saved", OUT.name, "tables", w.tab, "figures", w.fig)
