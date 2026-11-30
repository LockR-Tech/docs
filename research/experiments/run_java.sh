#!/usr/bin/env bash
# Runs E4 (payment webhook), E5b, E5c and E5d (PIN lockout) on PostgreSQL 16, on clean copies of the backend repository
# (git archive): as built (commit BEFORE), with the candidate fix of C4 on top of it, and after the product fix of the PIN
# rule (commit AFTER). The repository itself is never modified.
#   usage: bash run_java.sh [copy-dir]        needs git, JDK 21, Maven, Python 3 and Docker
set -euo pipefail
export MSYS2_ARG_CONV_EXCL="-DargLine="                     # Git Bash must not rewrite the JDBC URL
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="${LOCKR_BACKEND:-$HERE/../../../backend}"
COPY="${1:-$(mktemp -d)}"
BEFORE="${LOCKR_BEFORE:-5fd0c30}" AFTER="${LOCKR_AFTER:-cd68147}" WEBHOOK="${LOCKR_WEBHOOK:-3bdbe24}"
PG=lockr-research-pg PORT=55432
mkdir -p "$COPY/as-built" "$COPY/product" "$COPY/webhook" "$HERE/results"
for v in as-built product webhook; do
  C="$BEFORE"; [ "$v" = product ] && C="$AFTER"; [ "$v" = webhook ] && C="$WEBHOOK"
  git -C "$BACKEND" archive "$C" | tar -x -C "$COPY/$v"
  P="$COPY/$v/payment-service/src/test/java/com/huynqb/laundrylocker/payment/experiment"
  I="$COPY/$v/iot-service/src/test/java/com/huynqb/laundrylocker/iot/experiment"
  mkdir -p "$P" "$I"
  cp "$HERE/java/E4WebhookExperiment.java" "$P/"
  cp "$HERE"/java/E5*.java "$I/"
  # iot-service has no in-memory database on its test class path (payment-service already has H2).
  python "$HERE/java/add_h2.py" "$COPY/$v/iot-service/pom.xml"
done
docker inspect "$PG" >/dev/null 2>&1 || docker run -d --name "$PG" -e POSTGRES_PASSWORD=labonly \
    -p "127.0.0.1:$PORT:5432" --memory=512m postgres:16 >/dev/null
until docker exec "$PG" pg_isready -U postgres >/dev/null 2>&1; do sleep 1; done
OUT="$HERE/results"
if command -v cygpath >/dev/null; then OUT="$(cygpath -m "$OUT")"; fi
run() {   # variant service test prefix output-file [extra -D]
  docker exec "$PG" psql -q -U postgres -c "DROP DATABASE IF EXISTS lab" -c "CREATE DATABASE lab"
  (cd "$COPY/$1" && mvn -q -pl "$2" -am test -Dtest="$3" -Dsurefire.failIfNoSpecifiedTests=false \
      -DargLine="-Dexperiment.results=$OUT -Dfile.encoding=UTF-8 -Duser.timezone=Asia/Ho_Chi_Minh -D$4.out=$5 -D$4.db.url=jdbc:postgresql://127.0.0.1:$PORT/lab -D$4.db.user=postgres -D$4.db.password=labonly ${6:-}")
}
run as-built payment-service E4WebhookExperiment e4 e4_runs.csv
run as-built payment-service E4WebhookExperiment e4 e4_runs_unique.csv -De4.unique=true
run webhook  payment-service E4WebhookExperiment e4 e4_runs_fixed.csv
run as-built iot-service E5PinLockoutExperiment e5 e5b_attempts.csv
run product  iot-service E5PinLockoutExperiment e5 e5b_attempts_fixed.csv
run as-built iot-service E5cWrongCodeThroughFeign e5 e5c_runs.csv
run product  iot-service E5cWrongCodeThroughFeign e5 e5c_runs_fixed.csv
run as-built iot-service E5dKioskCode e5 e5d_runs.csv
run product  iot-service E5dKioskCode e5 e5d_runs_fixed.csv
VERSION="$(docker exec "$PG" psql -U postgres -Atc 'show server_version')"
echo "{\"backend_commit\": \"$BEFORE\", \"backend_commit_after\": \"$AFTER\", \"finished_utc\": \"$(date -u +%FT%TZ)\", \"database\": \"PostgreSQL $VERSION (local container)\"}" \
    > "$OUT/java_manifest.json"
echo "backend $BEFORE and $AFTER: E4, E5b, E5c and E5d done on PostgreSQL $VERSION"
