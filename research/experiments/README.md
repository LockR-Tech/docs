# Experiments of the Research Component (C1–C5)

Re-run everything: `bash run_all.sh` (about 1.5 h). Nothing here touches the real cabinet, the drone or production, except
`api_latency.py` (300 GET requests to public endpoints) and the `field_query*.sql` files (read-only, run by hand on the production database).

| Script | Challenge | Product code under test | Output in `results/` |
|---|---|---|---|
| `e1_duplicate_command.py` | C1 | `iot/services/locker_service.py`, `iot/hardware/lid_controller.py` on `FakePins` | `e1_runs.csv` |
| `e2_release_sync.py` | C2 | the above + `iot/drone-iot/lockr_drone/{delivery,release,mqtt_publisher}.py` | `e2_runs.csv` |
| `e3_telemetry.py` | C3 | `iot/drone-iot/main.py` as a child process | `e3_summary.csv`, `e3_recovery.csv`, `e3_messages.csv` |
| `java/E4WebhookExperiment.java` | C4 | `payment-service` `PaymentService`, `SepayService` | `e4_runs.csv`, `e4_runs_unique.csv`, `e4_runs_fixed.csv` |
| `e5_ble_token.py` | C5 | `iot/services/ble_open_token.py` | `e5a_attempts.csv`, `e5a_attempts_fixed.csv` |
| `java/E5PinLockoutExperiment.java` | C5 | `iot-service` `IotService.verifyAccess` (stubbed order client) | `e5b_attempts.csv`, `e5b_attempts_fixed.csv` |
| `java/E5cWrongCodeThroughFeign.java` | C5 | the same, through the real Feign client and circuit breaker | `e5c_runs.csv`, `e5c_runs_fixed.csv` |
| `java/E5dKioskCode.java` | C5 | wrong codes sent like the kiosk (code only), through the same client | `e5d_runs.csv`, `e5d_runs_fixed.csv` |
| `candidate_fix.py`, `java/apply_candidate_fix.py` | C1, C4, C5 token | laboratory versions of the fixes (first measurement). The product fixes of 30/11/2026 replaced them: files ending in `_fixed` now come from the product (`product_fix.json`) | `e1_*fixed*`, `e4_runs_fixed.csv`, `e5a_*fixed*` |
| `field_query.sql`, `field_analysis.py` | C2 | log of CAB-TU01 | `field_cab_tu01.csv`, `field_summary.json` |
| `field_query_latency.sql`, `field_latency.py` | N2, N3 (parts) | deployed system | `field_latency.csv`, `field_latency.json` |
| `field_query_flight.sql`, `field_flight.py` | C2, C3 | one delivery to CAB-TU01 in production (order #251, 04/12/2026); no coordinates selected | `field_flight.json` |
| `api_latency.py`, `availability_probe.py` | N1, N6 (parts) | deployed API | `api_latency.*`, `availability.csv` |
| by hand, 30/11/2026 | C5 | deployed kiosk path after the fix (six made-up codes at a demonstration locker) | `prod_lockout.json` |
| `analysis.py` | – | – | `summary.json`, charts in `../figures` and `../figures/vi` |
| `build_report.py`, `build_report_vi.py` | – | – | `../Research_Component_Report_LockR.docx`, `…_VI.docx` |

Requirements: Python 3.12 (`requirements.txt`, plus `python-docx` for the report), JDK 21, Maven, Docker, Node (figures), the repositories
`iot` and `backend` next to `docs` (or `LOCKR_ROOT` / `LOCKR_BACKEND`).

What is simulated: GPIO pins, the autopilot (synthetic MAVLink), the MQTT broker (`mini_broker.py`, in-process), in E2 the Java back end
(`Relay`), in E4, E5b and E5c order-service and RabbitMQ. E4, E5b and E5c run on PostgreSQL 16 in a throw-away Docker container
(`lockr-research-pg`, 127.0.0.1:55432). `results/h2` keeps the first execution on H2, which is not used: it showed far more double
records than PostgreSQL. E4 W3/W4 and E5b P6 depend on thread timing: their counts change between executions.

The product was fixed on 30/11/2026: PIN lockout (backend `cd68147`, #159), simultaneous webhooks (backend `3bdbe24`, #160), command
memory and Bluetooth nonces across restarts (iot `0a0893d`, #55). Files ending in `_fixed` are measured on those commits, the others on
`5fd0c30` / `9eb7098`; `run_java.sh` takes the backend commits from the history. `cabinet_rig.py` and `e5_ble_token.py` detect the fixed
iot code and use it for FIXED; on the old code they install `candidate_fix.py`.
