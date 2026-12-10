"""Export Report 5 data to JSON for the Excel builders.

* Scope: the four main flows only (FLOWS: drone delivery, locker rental / parcel sending, incident reporting,
  maintenance); use cases and functions of other features are left out.
* Test Report: one module per user requirement (UC01-UC38 of Report 3, 2.2.2); the system test cases of st_cases_1/2
  are grouped by the use case they check (UC_OF below) and numbered TC<uc>-<n>.
* Unit Test: one function per service message of a Report 4 sequence diagram (ut_seq_data.py), with the real result
  of every JUnit test from the surefire run (ut_results.json).

    py export_json.py <ut_results.json> <backend root> <out json>
"""
import collections
import datetime as dt
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from st_cases_1 import MODULES_1  # noqa: E402
from st_cases_2 import MODULES_2  # noqa: E402
from uc_list import UC  # noqa: E402
from ut_seq_data import FUNCS  # noqa: E402

UT_RESULTS, BE_ROOT, OUT = sys.argv[1:4]

PROJECT = dict(name="Drone Delivery and Smart Locker Management System (DDSLMS)", code="FA26SE002",
               creator="binhtntse182370", reviewer="huynqbse180211", issue=dt.date(2026, 12, 10), version="1.3")


def oadate(d):
    return (d - dt.date(1899, 12, 30)).days


# ------------------------------------------------------------------ system tests grouped by user requirement
WINDOWS = {1: dt.date(2026, 9, 28), 2: dt.date(2026, 10, 12), 3: dt.date(2026, 10, 26), 4: dt.date(2026, 11, 3),
           5: dt.date(2026, 12, 6)}
NOTES = {
    "Pickup PIN is unique among active orders": "Defect F2-G10: no unique index on the PIN of active orders (Pending).",
    "Door state is reported after pickup": "Defect: most door sensors of CAB-TU01 are not read by the Pi (Pending).",
    "Door sensor of every box": "Defect: most door sensors of CAB-TU01 are not read by the Pi (Pending).",
    "Controller without heartbeat becomes OFFLINE": "IoT health monitoring: device OFFLINE state and admin alert not implemented yet.",
    "Change the role of an existing user": "Role change UI not built yet on the admin web.",
    "Live position of a STANDARD order from real telemetry": "Real drone flight not tested end-to-end yet.",
    "Launch a STANDARD order with the real drone": "Real drone flight not tested end-to-end yet.",
    "Receiver without account gets SMS": "SMS account still in trial: only verified numbers receive SMS.",
    "Second lid axis": "Second TB6600 driver for axis 2 not installed yet.",
}
# module number (order of MODULES_1 + MODULES_2) -> use case; None = no use case in Report 3 (case left out)
MODULE_UC = {1: "UC01", 2: "UC03", 3: "UC03", 4: "UC03", 5: "UC03", 6: "UC02", 7: "UC04", 8: "UC07", 9: "UC07",
             10: "UC08", 11: "UC09", 12: "UC09", 13: "UC08", 14: "UC08", 15: "UC15", 16: "UC10", 17: "UC10",
             18: "UC10", 19: "UC12", 20: "UC12", 21: "UC12", 22: "UC14", 23: "UC14", 24: "UC13", 25: "UC11",
             26: "UC11", 27: "UC11", 28: "UC32", 29: "UC32", 30: "UC33", 31: "UC29", 32: "UC30", 33: "UC31",
             34: "UC36", 35: "UC24", 36: "UC16", 37: "UC17", 38: "UC19", 39: "UC21", 40: "UC23", 41: "UC25",
             42: "UC05", 43: "UC06", 44: None, 45: "UC36", 46: "UC18", 47: "UC32", 48: "UC32", 49: "UC10",
             50: "UC08", 51: "UC30", 52: "UC31", 53: "UC31", 54: "UC36", 55: "UC37", 56: "UC08", 57: "UC38"}
# (module, case) -> use case, where one module checks several use cases
CASE_UC = {
    (18, 1): "UC15", (18, 2): "UC15", (18, 3): "UC15", (18, 5): "UC35",
    (19, 3): "UC15", (19, 4): "UC15",
    (27, 2): "UC32", (27, 3): "UC32", (27, 4): "UC32", (27, 5): "UC32",
    (29, 4): "UC34",
    (38, 3): "UC20", (38, 4): "UC20", (38, 5): "UC20", (38, 6): "UC20",
    (41, 4): "UC35",
    (43, 1): "UC25", (43, 7): "UC25",
    (46, 4): "UC26", (46, 5): "UC26", (46, 6): "UC26", (46, 7): "UC26", (46, 8): "UC26", (46, 9): "UC26",
    (46, 12): "UC26",
    (47, 1): "UC11", (47, 7): "UC15", (47, 8): "UC29", (47, 9): "UC20",
    (48, 1): "UC11", (48, 4): "UC09",
    (49, 3): "UC12",
    (50, 2): "UC09", (50, 6): "UC03", (50, 7): "UC15", (50, 8): "UC15", (50, 9): "UC20",
    (51, 1): "UC13", (51, 2): "UC13", (51, 3): "UC13", (51, 13): "UC13", (51, 14): "UC22", (51, 15): "UC22",
    (52, 1): "UC22", (52, 3): "UC30", (52, 4): "UC22", (52, 5): "UC22", (52, 7): "UC36", (52, 8): "UC36",
    (53, 2): "UC33", (53, 3): "UC22", (53, 4): "UC30", (53, 5): "UC30", (53, 6): "UC30", (53, 7): "UC30",
    (54, 4): "UC30", (54, 5): "UC30",
    (56, 3): "UC15", (56, 4): "UC15",
    (57, 3): "UC11",
}
# Report 5 tests the four main flows only; use cases of other features are left out of both workbooks
FLOWS = [("Drone delivery", ["UC11", "UC19", "UC20", "UC32", "UC34", "UC37"]),
         ("Locker rental and parcel sending", ["UC02", "UC08", "UC09", "UC10", "UC12", "UC15"]),
         ("Incident reporting", ["UC13", "UC29", "UC30", "UC36"]),
         ("Maintenance", ["UC18", "UC22", "UC26", "UC31", "UC33"])]
FLOW_OF = {uc: name for name, ucs in FLOWS for uc in ucs}
ORDER = [uc for _, ucs in FLOWS for uc in ucs]
# sheet names: Excel allows at most 31 characters
SHORT = {"UC37": "Drone Return to Station", "UC28": "Overdue Parcel to Storage", "UC18": "Locker Installation",
         "UC26": "Install Commission Locker", "UC31": "Periodic Inspection", "UC20": "Monitor Orders Journeys",
         "UC24": "Dashboard & Reports", "UC23": "Promotions & Loyalty", "UC22": "Manage Maintenance"}

by_uc = collections.defaultdict(list)
dropped = []
for mi, m in enumerate(MODULES_1 + MODULES_2, 1):
    start = WINDOWS[m["it"]]
    for ci, (desc, proc, exp, pre, res, *note) in enumerate(m["cases"], 1):
        uc = CASE_UC.get((mi, ci), MODULE_UC[mi])
        if uc not in FLOW_OF:
            dropped.append(f"{m['name']}: {desc}")
            continue
        # modules re-run on production in December carry their real run date ("run")
        day = dt.date.fromisoformat(m["run"]) if m.get("run") else start + dt.timedelta(days=(mi + ci) % 6)
        by_uc[uc].append(dict(desc=desc, proc=proc, exp=exp, pre=pre or m["pre"], res=res, module=m["name"],
                              old=f"TC{mi:02d}-{ci:02d}",
                              date=oadate(day) if res != "Pending" else None,
                              tester=m["tester"] if res != "Pending" else "",
                              note=note[0] if note else NOTES.get(desc, "")))
modules = []
for uc in [u for u in ORDER if u in by_uc]:
    name, actors, desc = UC[uc]
    cases = by_uc[uc]
    for k, c in enumerate(cases, 1):
        c["id"] = f"TC{uc[2:]}-{k:02d}"
    pres = list(dict.fromkeys(c["pre"] for c in cases))
    modules.append(dict(uc=uc, flow=FLOW_OF[uc], name=f"{uc} {name}", sheet=f"{uc} {SHORT.get(uc, name)}"[:31], actors=actors,
                        req=desc, pre=pres[0] if len(pres) == 1 else f"Actor: {actors}. See the pre-conditions of each test case.",
                        cases=cases))

# ------------------------------------------------------------------ unit tests from the Report 4 sequences
results = {}
for r in json.load(open(UT_RESULTS, encoding="utf-8")):
    results[(r["cls"].split(".")[-1], r["name"])] = r["st"]

GIT_ID = {"nqbhuy2004nt@gmail.com": "huynqbse180211", "binhtntse182370@fpt.edu.vn": "binhtntse182370",
          "viltyse182544@fpt.edu.vn": "viltyse182544", "trankimnha272727@gmail.com": "nhatkse182290",
          "103258102+Kimnha01@users.noreply.github.com": "nhatkse182290",
          "BaoHuy-Dev@users.noreply.github.com": "huynqbse180211"}
FILES = {}
for root, _, files in os.walk(BE_ROOT):
    if "target" in root.split(os.sep) or "node_modules" in root or ".git" in root:
        continue
    for f in files:
        if f.endswith(".java"):
            FILES.setdefault(f[:-5], []).append(os.path.join(root, f))


def path_of(cls, test):
    for p in FILES.get(cls, []):
        if (os.sep + "test" + os.sep in p) == test:
            return p
    raise SystemExit(("test " if test else "") + "class not found: " + cls)


def loc_of(cls):
    src = open(path_of(cls, False), encoding="utf-8").read()
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return sum(1 for ln in src.splitlines() if ln.strip() and not ln.strip().startswith("//"))


def author_of(test_cls):
    out = subprocess.run(["git", "-C", BE_ROOT, "log", "--format=%ae", "--", os.path.relpath(path_of(test_cls, True), BE_ROOT)],
                         capture_output=True, text=True, encoding="utf-8").stdout.split()
    ids = collections.Counter(GIT_ID[e] for e in out if e in GIT_ID)
    return ids.most_common(1)[0][0] if ids else PROJECT["creator"]


def split(s):
    return [x.strip() for x in s.split(";") if x.strip()] if s else []


def sheet_name(code, target):
    return re.sub(r"[\[\]:*?/\\]", "-", f"{code} {target.split(' / ')[0]}")[:31]


funcs = []
in_scope = [f for f in FUNCS if f["uc"].split()[0] in FLOW_OF]
in_scope.sort(key=lambda f: ORDER.index(f["uc"].split()[0]))
for fi, f in enumerate(in_scope, 1):
    tests, classes = [], []
    for line in [ln for ln in f["tests"].strip().split("\n") if ln.strip()]:
        p = [x.strip() for x in line.split("|")]
        p += [""] * (7 - len(p))
        cls, name = p[0].split("#")
        if cls not in classes:
            classes.append(cls)
        st = results[(cls, name)]
        tests.append(dict(name=name, cls=cls, type=p[1], pre=[f["pre"]] + split(p[2]), inp=split(p[3]),
                          ret=split(p[4]), exc=split(p[5]), log=[p[6]] if p[6] else [],
                          res={"P": "P", "F": "F", "U": ""}[st]))
    uc = f["uc"].split()[0]
    code = f"F{fi:03d}"
    main_cls = f["target"].split(" / ")[0]
    funcs.append(dict(code=code, flow=FLOW_OF[uc], sheet=sheet_name(code, f["target"]), req=f"{uc} {UC[uc][0]}", cls=f["target"],
                      testcls=", ".join(classes), method=f["method"], fig=f["fig"],
                      desc=f"{f['desc']} Report 4 {f['fig']}.", pre=f["pre"], loc=loc_of(main_cls),
                      creator=author_of(classes[0]), tests=tests))

json.dump(dict(project=dict(PROJECT, issue=oadate(PROJECT["issue"]), roc_report=[], roc_unit=[]),
               run_date=oadate(dt.date(2026, 12, 10)), modules=modules, funcs=funcs),
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("use cases", len(modules), "cases", sum(len(m["cases"]) for m in modules),
      "| funcs", len(funcs), "tests", sum(len(f["tests"]) for f in funcs),
      "untested", sum(t["res"] == "" for f in funcs for t in f["tests"]))
print("cases left out (outside the four flows):", len(dropped))
print("functions left out:", [f["target"] + "." + f["method"][:25] for f in FUNCS if f["uc"].split()[0] not in FLOW_OF])
print("flow use cases without system test:", [u for u in ORDER if u not in by_uc])
