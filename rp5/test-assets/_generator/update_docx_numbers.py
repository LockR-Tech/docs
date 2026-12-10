"""Bring the numbers, TC IDs and figures of Report5_Test Documentation in line with the rebuilt workbooks.

The document is edited in place (it carries hand edits that build_docx.py does not know about); only the texts below
and the two statistics figures change.

    py update_docx_numbers.py <docx> <r5data.json> <unit_test_statistics.png> <test_statistics.png> <old unit png> <old test png>
"""
import collections
import copy
import hashlib
import json
import shutil
import sys
import zipfile

from docx import Document

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from uc_list import UC  # noqa: E402

DOCX, DATA, NEW_UT_PNG, NEW_ST_PNG, OLD_UT_PNG, OLD_ST_PNG = sys.argv[1:7]
d = json.load(open(DATA, encoding="utf-8"))
mods, funcs = d["modules"], d["funcs"]
cases = [c for m in mods for c in m["cases"]]
res = collections.Counter(c["res"] for c in cases)
n_tc, n_p, n_f, n_pe = len(cases), res["Passed"], res["Failed"], res["Pending"]
cov = round((n_p + n_f) * 100 / n_tc, 2)
succ = round(n_p * 100 / n_tc, 2)
tests = [t for f in funcs for t in f["tests"]]
ty = collections.Counter(t["type"] for t in tests)
n_ut, n_fn = len(tests), len(funcs)
pct = {k: f"{round(ty[k] * 100 / n_ut, 2):.2f}%" for k in "NAB"}
uc_of = {c["old"]: (c["id"], m["name"]) for m in mods for c in m["cases"]}

FLOWS = list(dict.fromkeys(m["flow"] for m in mods))

OUT_OF_SCOPE = ("•Features outside the four main flows of DDSLMS: sign up and sign in, profile, store and locker search, "
                "vouchers and promotions, loyalty point exchange, refund processing, notifications, dashboard and revenue "
                "reports, business settings and scheduled jobs, AI assistant and knowledge base, process guides and "
                "Bluetooth opening. Their automated tests still run in the backend CI but are not reported in the two workbooks.")
TEXT = [
    ("Functional testing covers 58 core functions across 17 feature groups, spanning all user roles and hardware/IoT interactions:",
     f"Functional testing covers the four main flows of DDSLMS: drone delivery, locker rental and parcel sending, incident reporting and maintenance. "
     f"They are tested through {len(mods)} user requirements (use cases) of Report 3, spanning the customer, receiver, locker technician, drone technician and administrator roles and the locker hardware:"),
    ("Documents 46 representative backend functions (F001–F046) totaling 517 unit test cases structured with Precondition, Input, Return, Exception and Log Message matrices",
     f"Documents {n_fn} backend functions of the four main flows (F001–F{n_fn:03d}), one per service message drawn in the sequence diagrams of Report 4, totaling {n_ut} unit test cases structured with Precondition, Input, Return, Exception and Log Message matrices; each Input row is a parameter value of the message and each Return row a return message of the diagram"),
    ("Documents 57 feature and regression modules totaling 379 test cases,",
     f"Documents one sheet per user requirement of the four main flows ({len(mods)} use cases of Report 3) totaling {n_tc} test cases,"),
    ("Across all 46 documented matrix functions (F001–F046, 517 UTCs): 517 Passed, 0 Failed and 0 Untested",
     f"Across all {n_fn} documented functions (F001–F{n_fn:03d}, {n_ut} UTCs, one per service message of the Report 4 sequence diagrams): {n_ut} Passed, 0 Failed and 0 Untested"),
    ("Across the 57 functional and regression modules in Report5_Test Report_LockR.xlsx (379 test cases), 356 Passed, 9 Failed, 14 Pending and 0 N/A, resulting in 96.31% test coverage and 93.93% test successful coverage.",
     f"Across the {len(mods)} user requirements of the four main flows in Report5_Test Report_LockR.xlsx ({n_tc} test cases), {n_p} Passed, {n_f} Failed, {n_pe} Pending and 0 N/A, resulting in {cov:.2f}% test coverage and {succ:.2f}% test successful coverage."),
    ("and the new flows of Modules 54–57 with demo accounts.",
     "and the new flows of 09–10/12/2026 with demo accounts."),
    ("the following 9 Failed test cases and 14 Pending test cases remain open",
     f"the following {n_f} Failed test cases and {n_pe} Pending test cases remain open"),
]
CELL = {
    "Cover, Functions, Statistics, F001–F046": f"Cover, Functions, Statistics, F001–F{n_fn:03d}",
    "46 functions / 517 UTCs (backed by 1,903 CI JUnit tests)": f"{n_fn} functions / {n_ut} UTCs (one per Report 4 sequence message; 1,903 CI JUnit tests run)",
    "Cover, Test Cases, Test Statistics, 57 Module Sheets": f"Cover, Test Cases, Test Statistics, {len(mods)} User Requirement Sheets (four main flows)",
    "57 modules / 379 TCs": f"{len(mods)} use cases / {n_tc} TCs",
    "517 / 0 / 0 (Total: 517)": f"{n_ut} / 0 / 0 (Total: {n_ut})",
}


def replace_in_paragraph(p, old, new):
    if old not in p.text:
        return False
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return True
    full = p.text.replace(old, new)
    for i, r in enumerate(p.runs):
        r.text = full if i == 0 else ""
    return True


def set_cell(cell, text):
    p = cell.paragraphs[0]
    for i, r in enumerate(p.runs):
        r.text = text if i == 0 else ""
    if not p.runs:
        p.add_run(text)


doc = Document(DOCX)
done = collections.Counter()
for p in doc.paragraphs:
    for old, new in TEXT:
        if replace_in_paragraph(p, old, new):
            done[old[:30]] += 1

for t in doc.tables:
    head = [c.text.strip() for c in t.rows[0].cells]
    for row in t.rows:
        for c in row.cells:
            if c.text.strip() in CELL:
                set_cell(c, CELL[c.text.strip()])
                done["cell"] += 1
    if head[:1] == ["Workbook"]:                                          # Table 4.1 covered areas
        for row in t.rows[1:]:
            set_cell(row.cells[4], "Drone delivery, locker rental and parcel sending, incident reporting, maintenance")
        done["t41"] += 1
    if head[:2] == ["Metric / Case Type", "Count"]:                       # Table 5.1
        for row in t.rows[1:]:
            k = {"Normal (N)": "N", "Abnormal (A)": "A", "Boundary (B)": "B"}.get(row.cells[0].text.strip())
            if k:
                set_cell(row.cells[1], str(ty[k])); set_cell(row.cells[2], pct[k]); done["t51"] += 1
    if head[:2] == ["Scope Group", "Modules"]:                            # Table 5.2
        set_cell(t.rows[0].cells[0], "Main Flow"); set_cell(t.rows[0].cells[1], "Use Cases")
        body = t.rows[1:-1]
        for row, flow in zip(body, FLOWS):
            g = [m for m in mods if m["flow"] == flow]
            label = f"{flow} ({', '.join(m['uc'] for m in g)})"
            gc = [c for m in g for c in m["cases"]]
            vals = [label, str(len(g)), str(len(gc)), str(sum(c["res"] == "Passed" for c in gc)),
                    str(sum(c["res"] == "Failed" for c in gc)), str(sum(c["res"] == "Pending" for c in gc))]
            for c, v in zip(row.cells, vals):
                set_cell(c, v)
        for c, v in zip(t.rows[-1].cells, ["Total", str(len(mods)), str(n_tc), str(n_p), str(n_f), str(n_pe)]):
            set_cell(c, v)
        done["t52"] += 1
    if head[:2] == ["TC ID", "Module"]:                                   # Tables 5.3 and 5.4
        set_cell(t.rows[0].cells[1], "User Requirement")
        for row in list(t.rows[1:]):
            old = row.cells[0].text.strip()
            if old in uc_of:
                set_cell(row.cells[0], uc_of[old][0]); set_cell(row.cells[1], uc_of[old][1]); done["tcid"] += 1
            elif old.startswith("TC") and old[2:4].isdigit() and int(old[2:4]) <= 57:   # case outside the four flows
                row._tr.getparent().remove(row._tr); done["tc_removed"] += 1
    if head[:4] == ["Feature", "Function", "Role", "Description"]:      # Table 1.1: scope = the four flows
        proto = copy.deepcopy(t.rows[1]._tr)
        for row in list(t.rows[1:]):
            row._tr.getparent().remove(row._tr)
        prev = None
        for m in mods:
            tr = copy.deepcopy(proto); t._tbl.append(tr)
            row = t.rows[-1]
            name, actors, desc = UC[m["uc"]]
            for c, v in zip(row.cells, [m["flow"] if m["flow"] != prev else "", f"{m['uc']} {name}", actors, desc]):
                set_cell(c, v)
            prev = m["flow"]
        done["t11_rows"] = len(mods)

# 1.2 Out of Scope: features outside the four flows
for i, p in enumerate(doc.paragraphs):
    if "Internal availability, banking core processing" in p.text:
        new = copy.deepcopy(p._p); p._p.addprevious(new)
        from docx.text.paragraph import Paragraph
        np = Paragraph(new, p._parent)
        for r in np.runs:                      # keep the bullet run, put the text in the tab run
            if "Internal availability" in r.text:
                r.text = "\t" + OUT_OF_SCOPE[1:]
            elif r.text != "•":
                r.text = ""
        done["out_of_scope"] += 1
        break
doc.save(DOCX)
print(dict(done))

# ---- statistics figures: replace the image bytes that equal the old PNGs
md5 = lambda b: hashlib.md5(b).hexdigest()
swap = {md5(open(OLD_UT_PNG, "rb").read()): open(NEW_UT_PNG, "rb").read(),
        md5(open(OLD_ST_PNG, "rb").read()): open(NEW_ST_PNG, "rb").read()}
tmp = DOCX + ".tmp"
n = 0
with zipfile.ZipFile(DOCX) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        b = zi.read(it.filename)
        if it.filename.startswith("word/media/") and md5(b) in swap:
            b = swap[md5(b)]; n += 1
        zo.writestr(it, b)
shutil.move(tmp, DOCX)
print("figures replaced:", n)
