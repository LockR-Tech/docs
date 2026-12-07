"""Collect the JUnit results of a backend `mvn test` run (target/surefire-reports/TEST-*.xml of every service) into
data/ut_results.json for export_json.py.  st: P = passed, F = failed / error, U = skipped (e.g. Testcontainers tests
when Docker is not running).

    python collect_surefire.py <backend root> <out json>
"""
import glob
import json
import os
import sys
import xml.etree.ElementTree as ET

BE, OUT = sys.argv[1:3]
rows = []
for f in sorted(glob.glob(os.path.join(BE, "*", "target", "surefire-reports", "TEST-*.xml"))):
    svc = os.path.relpath(f, BE).split(os.sep)[0]
    for tc in ET.parse(f).getroot().iter("testcase"):
        st = "P"
        if tc.find("failure") is not None or tc.find("error") is not None:
            st = "F"
        elif tc.find("skipped") is not None:
            st = "U"
        name = tc.get("name").strip()
        rows.append(dict(svc=svc, cls=tc.get("classname"), name=name, st=st, time=tc.get("time")))
json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
count = {k: sum(r["st"] == k for r in rows) for k in "PFU"}
print(len(rows), "tests", count)
