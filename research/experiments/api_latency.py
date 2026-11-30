"""Single-client latency of three public read endpoints of the deployed API (sequential, keep-alive, 0.3 s apart).

This is NOT requirement N1 (100 concurrent sessions); it only gives the unloaded response time seen by one client.
"""
import http.client
import json
import time
from datetime import date

from common import RESULTS, percentile, write_csv

HOST, N = "api.locker-drone.tech", 100
PATHS = ["/api/lockers", "/api/stores", "/api/iot/ble/public-key"]
conn = http.client.HTTPSConnection(HOST, timeout=20)
conn.request("GET", PATHS[2], headers={"User-Agent": "latency-probe"})
conn.getresponse().read()                                    # connection set-up is not measured
rows = []
for i in range(N):
    for p in PATHS:
        t = time.perf_counter()
        conn.request("GET", p, headers={"User-Agent": "latency-probe"})
        r = conn.getresponse()
        r.read()
        rows.append({"path": p, "n": i + 1, "status": r.status, "ms": round((time.perf_counter() - t) * 1000, 1)})
        time.sleep(0.3)
write_csv("api_latency.csv", rows)
ms = [r["ms"] for r in rows]
out = {"n": len(rows), "ok": sum(r["status"] == 200 for r in rows), "date": date.today().strftime("%d/%m/%Y"),
       "p50_ms": round(percentile(ms, 50), 1), "p95_ms": round(percentile(ms, 95), 1), "max_ms": max(ms),
       "by_path": {p: {"p50_ms": round(percentile([r["ms"] for r in rows if r["path"] == p], 50), 1),
                       "p95_ms": round(percentile([r["ms"] for r in rows if r["path"] == p], 95), 1)} for p in PATHS}}
(RESULTS / "api_latency.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
