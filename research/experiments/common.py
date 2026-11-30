"""Shared helpers: repository paths, result files and run manifest."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.getenv("LOCKR_ROOT", HERE.parents[2]))        # folder that holds docs/, iot/, backend/
IOT = ROOT / "iot"
RESULTS = HERE / "results"
RESULTS.mkdir(exist_ok=True)


def git_commit(repo: Path) -> str:
    try:
        out = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
        dirty = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "-uno"], capture_output=True, text=True)
        return out.stdout.strip() + ("-dirty" if dirty.stdout.strip() else "")
    except OSError:
        return "unknown"


def write_csv(name: str, rows: list) -> None:
    with open(RESULTS / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def write_manifest(name: str, started: float, **extra) -> None:
    sources = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(HERE.glob("*.py"))}
    data = {
        "experiment": name,
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "duration_s": round(time.time() - started, 1),
        "iot_commit": git_commit(IOT),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "processor": platform.processor(),
        "source_sha256_16": sources,
        **extra,
    }
    (RESULTS / f"{name}_manifest.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def percentile(values, q: float) -> float:
    """Linear interpolation between closest ranks (the same definition as numpy's default)."""
    s = sorted(values)
    if not s:
        return float("nan")
    k = (len(s) - 1) * q / 100.0
    lo = int(k)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def wait_for(predicate, timeout_s: float, step_s: float = 0.002) -> bool:
    end = time.perf_counter() + timeout_s
    while time.perf_counter() < end:
        if predicate():
            return True
        time.sleep(step_s)
    return predicate()
