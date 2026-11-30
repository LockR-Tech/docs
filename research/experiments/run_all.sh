#!/usr/bin/env bash
# One command to repeat every laboratory experiment, the analysis, the figures and the report.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
PY="${PYTHON:-python}"
"$PY" e5_ble_token.py 100
"$PY" e5_ble_token.py 100 FIXED                 # FIXED = iot after the fix (0a0893d) when the iot repository has it
"$PY" e1_duplicate_command.py 30
"$PY" e1_duplicate_command.py 30 FIXED
"$PY" e2_release_sync.py 30
"$PY" e3_telemetry.py 1.0
bash run_java.sh
"$PY" api_latency.py
"$PY" availability_probe.py 60
# Field record: run field_query.sql and field_query_latency.sql on the server by hand, then:
#   python field_analysis.py field_raw.txt ; python field_latency.py raw.txt
"$PY" analysis.py
node ../figures/render.mjs
"$PY" ../figures/draw_fig1.py en
"$PY" ../figures/draw_fig1.py vi
"$PY" build_report.py
"$PY" build_report_vi.py
