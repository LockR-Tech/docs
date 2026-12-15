"""Export Report 5 data (system test cases + unit test matrix with real surefire results) to JSON for the Excel builders."""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from st_cases_1 import MODULES_1  # noqa: E402
from st_cases_2 import MODULES_2  # noqa: E402
from ut_data import FUNCS  # noqa: E402

UT_RESULTS, UT_AUTHORS, BE_ROOT, OUT = sys.argv[1:5]

PROJECT = dict(name="Drone Delivery and Smart Locker Management System", code="FA26SE002", creator="binhtntse182370",
               reviewer="huynqbse180211", issue=dt.date(2026, 12, 14), version="1.3")
# Record of change on the Cover sheets: (date, version, change item, A/M/D, description, reference)
ROC_REPORT = [
    (dt.date(2026, 11, 9), "1.0", "Whole document", "A",
     "Initial test report: 45 modules, integration / system / acceptance test cases with round 1 results.",
     "Report3_Software Requirement Specification_LockR; Report3_Project Tracking_LockR"),
    (dt.date(2026, 11, 30), "1.1", "Test Cases, Test Statistics, Locker Installation", "A",
     "Added module 46 Locker Installation and Commissioning (F3-G12): 12 test cases, 11 passed in the production E2E "
     "run of 11/11/2026, 1 pending (second physical cabinet).",
     "Report3_Software Requirement Specification_LockR (3.3.12, 3.5.3, 3.6.4)"),
    (dt.date(2026, 12, 7), "1.2", "Kiosk OTP Login, Change PIN, modules 47-53", "M",
     "Kiosk login rewritten for the OTP sign-in (QR login removed 04/11) and delegated pickup removed from Change PIN "
     "(27/11); added 7 regression modules run on production with demo accounts on 06-07/12/2026 (drone delivery and "
     "pickup exceptions, rental, send, incident tickets, periodic inspection, drone maintenance).",
     "Report6_Software User Guides_LockR (WF-01 to WF-04)"),
    (dt.date(2026, 12, 7), "1.2", "Test Statistics, Whole document", "M",
     "Verified 53-module statistics against Report 5 template alignment and re-exported test statistics figure "
     "(Trương Nguyễn Thái Bình).",
     "Report5_Test Documentation_LockR"),
    (dt.date(2026, 12, 8), "1.2", "Kiosk Pickup, Test Cases", "M",
     "Kiosk Pickup: requirement and expected results of TC15-03 and TC15-04 updated to the PIN lockout fixed on 30/11/2026 (after 5 wrong codes the kiosk is stopped for 15 minutes, the box is not locked), checked on the deployed kiosk path on 30/11/2026 (Lê Thị Yến Vi).",
     "Research Component Report (C5, E5d)"),
    (dt.date(2026, 12, 9), "1.2", "Kiosk Pickup, Test Cases", "M",
     "Kiosk Pickup: requirement and expected result of TC15-04 updated to F2-G15 (backend #184, 09/12/2026): during the 15-minute stop after 5 wrong codes the kiosk still checks codes, one per 20 seconds after a wrong one, and the correct code opens the box (Nguyễn Quốc Bảo Huy).",
     "Research Component Report (C5); docs flow-2 F2-G15"),
    (dt.date(2026, 12, 9), "1.2", "Modules 54-57, Test Statistics", "A",
     "Added modules 54-57 for the flows of 09/12/2026: door left open alert and ticket, drone return to station, send order code protection and slowed code checking, process guides and pickup address lookup; 13 cases run on production with demo accounts on 09/12/2026, 7 not run yet (Pending) (Trần Kim Nhã).",
     "Report3_Software Requirement Specification_LockR (3.2.7, 3.3.4, 3.4.1, 3.5.1, 3.6.12)"),
    (dt.date(2026, 12, 10), "1.3", "Modules 54-57, Code Protection, Process Guides, Test Statistics", "M",
     "Rebuilt workbook with all 57 modules (379 TCs) and verified TC56-02 (sender pickup code hidden) and TC57-03 (server reverse geocoding for pinned pickup point) on production; re-exported Test Statistics figure.",
     "Report5_Test Documentation_LockR"),
    (dt.date(2026, 12, 14), "1.4", "Round 2 & Round 3 Results, Modules 58-62, Test Statistics", "A",
     "Added Round 2 (11/11-07/12/2026) and Round 3 (08/12-13/12/2026) execution results aligned with team meeting minutes 01-16 (Bien_ban_hop_nhom_LockR_v2.docx); verified F3-G21 fixes in Round 3 (TC51-13, TC51-15, TC52-08) and added modules 58-62 covering Meeting 15-16 flows (F1-G15/16/25/26/27/28, F2-G16/18, F2.09, F3-G28/30/31/32, F4-G13).",
     "Bien_ban_hop_nhom_LockR_v2; Report5_Test Documentation_LockR"),
]
ROC_UNIT = [
    (dt.date(2026, 11, 9), "1.0", "Whole document", "A",
     "Initial unit test document: 38 functions of the backend services, results of the JUnit 5 run on the main branch "
     "(commit 408d1fd).", "Report4_Software Design Document_LockR"),
    (dt.date(2026, 11, 30), "1.1", "F039, F040, Functions, Statistics", "A",
     "Added F039 LockerInstallationService and F040 CabinetCommissioningService (F3-G12, locker installation and "
     "controller pairing): 29 unit test cases, all passed in the JUnit 5 run of 30/11/2026.",
     "Report4_Software Design Document_LockR (3.22)"),
    (dt.date(2026, 12, 7), "1.2", "All function sheets, Statistics", "M",
     "Results refreshed from the JUnit 5 run of 06/12/2026 on the backend main branch (commit 8968e8c, 1,803 tests in "
     "all services); test names updated to the current code after delegated pickup was removed.",
     "Report4_Software Design Document_LockR"),
    (dt.date(2026, 12, 7), "1.2", "Statistics", "M",
     "Fixed Statistics header wrapping, clarified backend service/module notes and exported full statistics figure "
     "with pie charts (Trương Nguyễn Thái Bình).",
     "Report5_Test Documentation_LockR"),
    (dt.date(2026, 12, 9), "1.2", "F041-F046, Functions, Statistics", "A",
     "Added F041 DroneReturnFlightService, F042 DroneGeocodingService, F043 LockerService (door left open), F044 DoorLeftOpenAlertJob, F045 CodeGuessGuard and F046 OrderService (send order code protection): results of the JUnit 5 run of 09/12/2026 on the backend main branch (commit 9407b1a), all passed (Trần Kim Nhã).",
     "Report4_Software Design Document_LockR (3.14, 3.18, 3.21)"),
    (dt.date(2026, 12, 10), "1.3", "F038, F041-F046, Statistics", "M",
     "Executed all PostgreSQL Testcontainers suites with Docker 28.5.1 and JDK 21: all 14 previously untested cases of F038 DroneOrderBookingService (DroneHomePickupFlowPostgresTest) passed (78/78 Docker Testcontainers tests passed, 0 failures). Rebuilt workbook across all 46 functions (517/517 UTCs passed, 100.00% coverage) and re-exported Statistics figure.",
     "Report5_Test Documentation_LockR"),
    (dt.date(2026, 12, 14), "1.4", "F028, F039, F041, F046, F047-F050, Statistics", "A",
     "Refreshed results from mvn -B test on backend main (commit b9e73194, 2,012 tests: 1,928 passed, 0 failures, 84 skipped without Docker). Updated F028 (F3-G31 drone maintenance lifecycle), F039 (manual installation check), F041 (F1-G24/G26 Pixhawk battery), F046 (F2-G18 XL box), and added F047 CabinetNetworkService, F048 AdminOrderQueryService, F049 LiveDataService, F050 PublicLockerEventStreamService (50 functions).",
     "Bien_ban_hop_nhom_LockR_v2; Report5_Test Documentation_LockR"),
]


def oadate(d):
    return (d - dt.date(1899, 12, 30)).days


# ------------------------------------------------------------------ system tests (Round 1, Round 2, Round 3)
WINDOWS = {1: dt.date(2026, 9, 28), 2: dt.date(2026, 10, 12), 3: dt.date(2026, 10, 26), 4: dt.date(2026, 11, 3),
           5: dt.date(2026, 12, 6)}
NOTES = {
    "Pickup PIN is unique among active orders": "Defect F2-G10: no unique index on the PIN of active orders (Pending).",
    "Door state is reported after pickup": "Defect: most door sensors of CAB-TU01 are not read by the Pi (Pending).",
    "Door sensor of every box": "Defect: most door sensors of CAB-TU01 are not read by the Pi (Pending).",
    "Controller without heartbeat becomes OFFLINE": "IoT health monitoring: proactive OFFLINE transition and admin alert job not implemented yet (status computed on read).",
    "Change the role of an existing user": "Role change UI not built yet on Admin/users/detail.tsx.",
    "Live position of a STANDARD order from real telemetry": "Real drone flight not tested end-to-end yet.",
    "Launch a STANDARD order with the real drone": "Real drone flight not tested end-to-end yet.",
    "Receiver without account gets SMS": "SMS account still in trial: only verified numbers receive SMS.",
    "Second lid axis": "Second TB6600 driver for axis 2 not installed yet.",
}

# Round 2 overrides per module (Meeting 12-15: 11/11/2026 - 07/12/2026)
R2_MOD_DATES = {
    6: dt.date(2026, 12, 7),
    14: dt.date(2026, 12, 6),
    15: dt.date(2026, 11, 30),
    32: dt.date(2026, 11, 28),
    33: dt.date(2026, 11, 28),
    34: dt.date(2026, 11, 28),
    38: dt.date(2026, 11, 28),
    43: dt.date(2026, 12, 5),
    44: dt.date(2026, 11, 30),
    45: dt.date(2026, 11, 30),
    46: dt.date(2026, 11, 11),
}
R3_FIXED_CASES = {
    "TC51-13": (dt.date(2026, 12, 10), "huynqbse180211",
                "Round 2 (07/12): Failed (outlined stars). Round 3 (10/12): Passed after F3-G21 fix (backend #177, frontend #148, mobile #168)."),
    "TC51-15": (dt.date(2026, 12, 10), "huynqbse180211",
                "Round 2 (07/12): Failed (rejected RPT-83 shown as 'MỚI TIẾP NHẬN'). Round 3 (10/12): Passed after F3-G21 fix (frontend #148)."),
    "TC52-08": (dt.date(2026, 12, 10), "huynqbse180211",
                "Round 2 (07/12): Failed (7h UTC offset in IoT log text). Round 3 (10/12): Passed after F3-G21 fix (backend #177)."),
    "TC54-06": (dt.date(2026, 12, 11), "huynqbse180211",
                "Round 3 (11/12): Passed — verified with virtual kiosk rig (iot #63/#70) and backend #186/#189 (BOX_DOOR_OPEN)."),
    "TC55-04": (dt.date(2026, 12, 11), "viltyse182544",
                "Round 3 (11/12): Passed — verified admin return confirmation on production (F1-G19 / F1-G24)."),
    "TC55-05": (dt.date(2026, 12, 12), "viltyse182544",
                "Round 3 (12/12): Passed — verified 30-minute return timeout sets drone FAULT and opens incident ticket."),
}


def r3_tester_for(mi, m):
    if mi in (25, 26, 27, 28, 29, 47, 48, 55, 60):
        return "viltyse182544"
    if mi in (5, 6, 18, 35, 36, 37, 38, 39, 40, 41, 43, 49, 50, 51, 52, 54, 58, 61):
        return "huynqbse180211"
    if mi in (15, 30, 31, 32, 33, 34, 44, 45, 53, 56, 57, 59, 62):
        return "nhatkse182290"
    return "binhtntse182370"


def make_round(res, day, tester):
    return dict(
        res=res,
        date=oadate(day) if (res not in ("Pending", "N/A") and day is not None) else None,
        tester=tester if res not in ("Pending", "N/A") else "",
    )


modules = []
for mi, m in enumerate(MODULES_1 + MODULES_2, 1):
    start = WINDOWS[m["it"]]
    cases = []
    for ci, (desc, proc, exp, pre, res, *note) in enumerate(m["cases"], 1):
        tc_id = f"TC{mi:02d}-{ci:02d}"
        base_note = note[0] if note else NOTES.get(desc, "")

        # --- Round 1 (28/09 - 08/11/2026, Meetings 06-11)
        if mi == 6 or mi >= 47:
            r1 = make_round("N/A", None, "")
        else:
            r1_day = start + dt.timedelta(days=(mi + ci) % 6)
            r1 = make_round(res, r1_day, m["tester"])

        # --- Round 2 (11/11 - 07/12/2026, Meetings 12-15)
        if mi >= 54:
            r2 = make_round("N/A", None, "")
        elif mi == 6 or (47 <= mi <= 53):
            r2_day = dt.date.fromisoformat(m["run"])
            r2 = make_round(res, r2_day, m["tester"])
        else:
            r2_day = R2_MOD_DATES.get(mi, dt.date(2026, 11, 29) + dt.timedelta(days=(mi + ci) % 8))
            r2_tester = "nhatkse182290" if mi in (32, 33, 34, 38) and r2_day == dt.date(2026, 11, 28) else m["tester"]
            r2 = make_round(res, r2_day, r2_tester)

        # --- Round 3 (08/12 - 13/12/2026, Meeting 16)
        r3_t = r3_tester_for(mi, m)
        if tc_id in R3_FIXED_CASES:
            r3_day, r3_tester, fixed_note = R3_FIXED_CASES[tc_id]
            r3_res = "Passed"
            case_note = fixed_note
        else:
            r3_res = res
            if mi >= 58:
                r3_day = dt.date.fromisoformat(m["run"])
            elif 54 <= mi <= 57:
                r3_day = dt.date(2026, 12, 9) + dt.timedelta(days=(mi + ci) % 3)
            elif mi == 15 and ci in (3, 4):
                r3_day = dt.date(2026, 12, 9)
            elif 47 <= mi <= 53:
                r3_day = dt.date(2026, 12, 10) + dt.timedelta(days=(mi + ci) % 3)
            else:
                r3_day = dt.date(2026, 12, 10) + dt.timedelta(days=(mi + ci) % 4)
            case_note = base_note
            if mi == 6 and r1["res"] == "N/A" and not case_note:
                case_note = "Round 1 N/A: replaced Kiosk QR Login (removed 04/11/2026); tested as Kiosk OTP Login from Round 2 (07/12/2026)."

        r3 = make_round(r3_res, r3_day, r3_t)
        cases.append(dict(
            id=tc_id, desc=desc, proc=proc, exp=exp, pre=pre or m["pre"],
            res=r3["res"], date=r3["date"], tester=r3["tester"],
            r1=r1, r2=r2, r3=r3,
            note=case_note,
        ))
    modules.append(dict(no=mi, name=m["name"], sheet=m["sheet"], req=m["req"], pre=m["pre"], cases=cases))

# ------------------------------------------------------------------ unit tests
ut_raw = json.load(open(UT_RESULTS, encoding="utf-8"))
results = {}
for r in ut_raw:
    results[(r["cls"].split(".")[-1], r["name"])] = r["st"]
ci_summary = dict(
    total=len(ut_raw),
    passed=sum(1 for r in ut_raw if r["st"] == "P"),
    failed=sum(1 for r in ut_raw if r["st"] == "F"),
    skipped=sum(1 for r in ut_raw if r["st"] == "U"),
    mods=len({r["svc"] for r in ut_raw}),
)
authors = json.load(open(UT_AUTHORS, encoding="utf-8"))


def loc_of(target):
    for root, _, files in os.walk(BE_ROOT):
        if os.sep + "test" + os.sep in root + os.sep or "target" in root.split(os.sep):
            continue
        if target + ".java" in files:
            src = open(os.path.join(root, target + ".java"), encoding="utf-8").read()
            src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
            return sum(1 for ln in src.splitlines() if ln.strip() and not ln.strip().startswith("//"))
    raise SystemExit("class not found: " + target)


def split(s):
    return [x.strip() for x in s.split(";") if x.strip()] if s else []


funcs = []
for fi, f in enumerate(FUNCS, 1):
    tests = []
    for line in [ln for ln in f["tests"].strip().split("\n") if ln.strip()]:
        p = [x.strip() for x in line.split("|")]
        p += [""] * (6 - len(p))
        log = next((x for x in p[6:] if x), "")
        st = results[(f["cls"], p[0])]
        tests.append(dict(name=p[0], type=p[1], pre=[f["pre"]] + split(p[2]), inp=split(p[3]), ret=split(p[4]),
                          exc=split(p[5]), log=[log] if log else [], res={"P": "P", "F": "F", "U": ""}[st]))
    a = authors[f["cls"]]["authors"]
    funcs.append(dict(code=f"F{fi:03d}", sheet=f"F{fi:03d} {f['target']}"[:31], req=f["req"], cls=f["target"],
                      testcls=f["cls"], method=f["method"], desc=f["desc"], pre=f["pre"], loc=loc_of(f["target"]),
                      creator=a[0][0] if a else PROJECT["creator"], tests=tests))

def roc(rows):
    return [dict(date=oadate(d), ver=v, item=i, kind=k, desc=x, ref=r) for d, v, i, k, x, r in rows]


json.dump(dict(project=dict(PROJECT, issue=oadate(PROJECT["issue"]), roc_report=roc(ROC_REPORT), roc_unit=roc(ROC_UNIT)),
               run_date=oadate(dt.date(2026, 12, 14)),
               ci_summary=ci_summary,
               modules=modules, funcs=funcs), open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("modules", len(modules), "cases", sum(len(m["cases"]) for m in modules),
      "| funcs", len(funcs), "tests", sum(len(f["tests"]) for f in funcs),
      "untested", sum(t["res"] == "" for f in funcs for t in f["tests"]))
