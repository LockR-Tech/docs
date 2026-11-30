"""Short availability sample of the deployed API: one health-type GET per minute (N6 asks for one month, every 5 minutes).

usage: python availability_probe.py <minutes>      writes results/availability.csv (one row per probe, flushed at once)
"""
import http.client
import sys
import time
from datetime import datetime, timezone

from common import RESULTS

HOST, PATH = "api.locker-drone.tech", "/api/iot/ble/public-key"
minutes = int(sys.argv[1]) if len(sys.argv) > 1 else 60
out = RESULTS / "availability.csv"
with out.open("w", encoding="utf-8", newline="\n") as f:
    f.write("utc,status,ms\n")
    for i in range(minutes):
        start = time.perf_counter()
        try:
            c = http.client.HTTPSConnection(HOST, timeout=10)
            c.request("GET", PATH, headers={"User-Agent": "availability-probe"})
            r = c.getresponse()
            r.read()
            status = str(r.status)
            c.close()
        except Exception as e:                               # a failed probe is a result, not an error of the script
            status = type(e).__name__
        ms = (time.perf_counter() - start) * 1000
        f.write(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ},{status},{ms:.1f}\n")
        f.flush()
        time.sleep(max(0.0, 60 - (time.perf_counter() - start)))
print("probes", minutes)
