"""Reads results/*.csv, writes results/summary.json and the result charts in ../figures.

    python analysis.py        needs numpy and matplotlib (requirements.txt)
Charts are drawn twice: English in ../figures, Vietnamese in ../figures/vi.
"""
import csv
import json
import math
from collections import OrderedDict, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from common import HERE, RESULTS, percentile

FIG = HERE.parent / "figures"
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "text.color": INK, "axes.edgecolor": "#bdbdbd",
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def rows(name):
    with open(RESULTS / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def grouped(data, *keys):
    out = OrderedDict()
    for r in data:
        out.setdefault(tuple(r[k] for k in keys) if len(keys) > 1 else r[keys[0]], []).append(r)
    return out


def num(values):
    return [float(v) for v in values if v not in ("", None)]


def wilson_upper(successes: int, n: int, z: float = 1.959964) -> float:
    """Upper bound of the 95 % Wilson interval for a proportion (for 'n of n' and '0 of n' results)."""
    p = successes / n
    centre = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre + half) / (1 + z * z / n)


S = {}

# ---- E1 ----
e1 = rows("e1_runs.csv") + rows("e1_runs_fixed.csv")
S["e1"] = {}
for (sc, v), part in grouped(e1, "scenario", "variant").items():
    lat = num(r["response_ms"] for r in part)
    S["e1"].setdefault(sc, {})[v] = dict(
        runs=len(part), received=sum(int(r["commands_received"]) for r in part),
        activations=sum(int(r["activations"]) for r in part), expected=sum(int(r["expected_activations"]) for r in part),
        extra=sum(int(r["extra_activations"]) for r in part), runs_with_extra=sum(int(r["extra_activations"]) > 0 for r in part),
        p50_ms=round(percentile(lat, 50), 1), p95_ms=round(percentile(lat, 95), 1), max_ms=round(max(lat), 1))
core = [sc for sc in S["e1"] if sc[:2] in ("T1", "T2", "T3", "T4")]      # the scenarios of the R3' guideline
S["e1_core"] = {v: dict(runs=sum(S["e1"][s][v]["runs"] for s in core),
                        runs_with_extra=sum(S["e1"][s][v]["runs_with_extra"] for s in core))
                for v in ("FULL", "NO_ID", "NO_POSITION", "NO_EXPIRY", "NONE", "FIXED")}

# ---- E2 ----
e2 = rows("e2_runs.csv")
S["e2"] = {}
for sc, part in grouped(e2, "scenario").items():
    gap, conf, travel = num(r["full_open_to_servo_s"] for r in part), num(r["confirm_to_servo_s"] for r in part), num(r["lid_travel_s"] for r in part)
    S["e2"][sc] = dict(runs=len(part), releases=sum(int(r["releases"]) for r in part),
                       expected=sum(int(r["expected_releases"]) for r in part), premature=sum(int(r["premature"]) for r in part),
                       timer_premature=sum(int(r["timer_premature"]) for r in part), correct=sum(int(r["correct"]) for r in part),
                       open_commands=sum(int(r["open_commands"]) for r in part),
                       motor_activations=sum(int(r["motor_activations"]) for r in part),
                       travel_s=round(sum(travel) / len(travel), 2) if travel else None,
                       gap_min=round(min(gap), 2) if gap else None, gap_p50=round(percentile(gap, 50), 2) if gap else None,
                       gap_max=round(max(gap), 2) if gap else None, conf_p50=round(percentile(conf, 50), 2) if conf else None)
S["e2_total"] = {k: sum(v[k] for v in S["e2"].values()) for k in ("runs", "premature", "timer_premature", "correct")}

# ---- E3 ----
S["e3"] = {r["scenario"]: r for r in rows("e3_summary.csv")}
S["e3_recovery"] = {}
for sc, part in grouped(rows("e3_recovery.csv"), "scenario").items():
    v = num(r["recovery_s"] for r in part)
    S["e3_recovery"][sc] = dict(events=len(part), recovered=len(v), min=round(min(v), 2), p50=round(percentile(v, 50), 2),
                                p95=round(percentile(v, 95), 2), max=round(max(v), 2))

# ---- E4 ----
S["e4"] = {}
for variant, name in (("as built", "e4_runs.csv"), ("unique index", "e4_runs_unique.csv"), ("after the fix", "e4_runs_fixed.csv")):
    S["e4"][variant] = {}
    for sc, part in grouped(rows(name), "scenario").items():
        S["e4"][variant][sc] = dict(
            runs=len(part), requests=sum(int(r["requests"]) for r in part), expected=sum(int(r["expected_transactions"]) for r in part),
            completed=sum(int(r["completed_records"]) for r in part), dup_records=sum(int(r["duplicate_records"]) for r in part),
            runs_dup_records=sum(int(r["duplicate_records"]) > 0 for r in part), money=sum(float(r["money_recorded"]) for r in part),
            money_expected=sum(float(r["money_expected"]) for r in part), events=sum(int(r["completed_events"]) for r in part),
            dup_events=sum(int(r["duplicate_events"]) for r in part), runs_dup_events=sum(int(r["duplicate_events"]) > 0 for r in part),
            errors=sum(int(r["errors"]) for r in part), mean_ms=round(sum(float(r["mean_ms"]) for r in part) / len(part), 1),
            max_ms=round(max(float(r["max_ms"]) for r in part), 1))

# ---- E5 ----
for key, name in (("e5a", "e5a_attempts.csv"), ("e5a_fixed", "e5a_attempts_fixed.csv")):
    S[key] = {}
    for sc, part in grouped(rows(name), "scenario").items():
        runs = {r["run"]: int(r["opened_in_run"]) for r in part}
        allowed = int(part[0]["allowed_per_run"])
        ms = num(r["verify_ms"] for r in part)
        codes = defaultdict(int)
        for r in part:
            codes[r["code"]] += 1
        S[key][sc] = dict(runs=len(runs), attempts=len(part), opened=sum(runs.values()), allowed=allowed * len(runs),
                          unauthorised=sum(max(0, o - allowed) for o in runs.values()), p50_ms=round(percentile(ms, 50), 3),
                          p95_ms=round(percentile(ms, 95), 3), codes=dict(codes))
for key, name in (("e5b", "e5b_attempts.csv"), ("e5b_fixed", "e5b_attempts_fixed.csv")):
    S[key] = {}
    for sc, part in grouped(rows(name), "scenario").items():
        by = grouped(part, "run")
        wrong = [sum(r["locked"] == "0" and r["accepted"] == "0" for r in x) for x in by.values()]    # codes tried without meeting the lock
        ms = num(r["verify_ms"] for r in part)
        S[key][sc] = dict(runs=len(by), attempts=len(part), accepted=sum(int(r["accepted"]) for r in part),
                          allowed=int(part[0]["allowed_openings"]) * len(by), locked_answers=sum(int(r["locked"]) for r in part),
                          runs_locked=sum(any(r["locked"] == "1" for r in x) for x in by.values()),
                          errors=sum(r["reason"] not in ("", "E_IOT_PIN_LOCKED") for r in part),
                          tried_min=min(wrong), tried_mean=round(sum(wrong) / len(wrong), 1), tried_max=max(wrong),
                          mean_ms=round(sum(ms) / len(ms), 2), p95_ms=round(percentile(ms, 95), 2))

S["e5c"] = {}
fixed_c = [dict(r, variant="product fix") for r in rows("e5c_runs_fixed.csv") if "(product)" in r["variant"]]
for v, part in grouped(rows("e5c_runs.csv") + fixed_c, "variant").items():
    S["e5c"][v] = dict(runs=len(part), wrong_codes=sum(int(r["wrong_codes"]) for r in part), wrong_accepted=sum(int(r["wrong_accepted"]) for r in part),
                       counted=sum(int(r["counted"]) for r in part), locked=sum(int(r["locked"]) for r in part),
                       right_after=sum(int(r["right_code_accepted_after"]) for r in part))

for key, name in (("e5d", "e5d_runs.csv"), ("e5d_fixed", "e5d_runs_fixed.csv")):
    S[key] = {}
    for sc, part in grouped(rows(name), "scenario").items():
        checked = [int(r["looked_up"]) for r in part]
        S[key][sc] = dict(runs=len(part), sent=int(part[0]["wrong_codes_sent"]), checked_min=min(checked), checked_max=max(checked),
                          stopped=sum(int(r["stopped"]) for r in part), other_served=sum(int(r["other_address_served"]) for r in part))

S["latency"] = json.loads((RESULTS / "field_latency.json").read_text(encoding="utf-8"))
probe = rows("availability.csv")
S["availability"] = dict(n=len(probe), ok=sum(r["status"] == "200" for r in probe), first=probe[0]["utc"], last=probe[-1]["utc"],
                         p95_ms=round(percentile(num(r["ms"] for r in probe if r["status"] == "200"), 95)))
S["field"] = json.loads((RESULTS / "field_summary.json").read_text(encoding="utf-8"))
(RESULTS / "summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False), encoding="utf-8")

# ---- charts ----
LABEL = {
    "en": {},
    "vi": {
        "S1 normal opening": "S1 mở bình thường", "S2 slow lid (5 times slower)": "S2 nắp chậm (chậm 5 lần)",
        "S4 result message lost, command resent": "S4 mất tin kết quả, gửi lại lệnh", "S5 backend update delayed 2 s": "S5 backend cập nhật trễ 2 s",
        "S6 release order delivered 5 times": "S6 lệnh thả đến 5 lần", "S7 forged release order while opening": "S7 lệnh thả giả khi nắp đang mở",
        "lid fully open": "nắp mở hết", "seconds from the fully open lid to the servo opening (bar = median)": "giây từ lúc nắp mở hết tới lúc servo mở (vạch = trung vị)",
        "N2 connection cut": "N2 đứt kết nối", "N3 broker outage 10 s": "N3 broker ngừng 10 s", "N4 autopilot loss: detection": "N4 mất autopilot: phát hiện",
        "N4 autopilot loss: recovery": "N4 mất autopilot: phục hồi", "N5 bridge restart": "N5 khởi động lại cầu nối",
        "seconds (one dot per event, bar = median)": "giây (mỗi chấm là một sự kiện, vạch = trung vị)",
        "Money recorded twice": "Ghi tiền hai lần", "Completion event sent twice": "Sự kiện hoàn tất gửi hai lần", "as built": "hiện tại", "unique index": "chỉ mục duy nhất",
        "after the fix": "sau khi sửa", "runs of 30": "số lượt trên 30", "W2 in sequence": "W2 lần lượt", "W3 at once, record exists": "W3 cùng lúc, đã có bản ghi",
        "W4 at once, no record": "W4 cùng lúc, chưa có bản ghi", "W5 after restart": "W5 sau khởi động lại", "controller update, 4 Nov 2026": "cập nhật bộ điều khiển 04/11/2026",
        "opened, STEP_COUNT confirmation": "mở, xác nhận STEP_COUNT", "reported open, no confirmation": "báo mở, không xác nhận", "failed, session closed": "thất bại, đóng phiên",
        "lid session on CAB-TU01 (24 Oct to 29 Nov 2026)": "phiên nắp của CAB-TU01 (24/10 đến 29/11/2026)", "open request to\n'lid open' (s)": "từ yêu cầu mở đến\n“nắp đã mở” (s)",
    },
}
COLOUR3 = (("as built", BLUE), ("unique index", ORANGE), ("after the fix", "#1f9d6b"))


def draw(lang):
    folder = FIG / "vi" if lang == "vi" else FIG
    folder.mkdir(exist_ok=True)

    def t(text):
        return LABEL[lang].get(text, text)

    def save(fig, name):
        fig.savefig(folder / name, dpi=220, bbox_inches="tight", facecolor="white")
        plt.close(fig)

    # E2 time from the fully open lid to the servo, one dot per run
    short = [k for k in S["e2"] if S["e2"][k]["releases"]]
    fig, ax = plt.subplots(figsize=(6.6, 2.5))
    for i, sc in enumerate(short):
        v = num(r["full_open_to_servo_s"] for r in e2 if r["scenario"] == sc)
        for j, x in enumerate(sorted(v)):
            ax.plot(x, i + ((j % 5) - 2) * 0.07, "o", ms=3.6, color=BLUE, mec="white", mew=0.4)
        ax.plot([percentile(v, 50)] * 2, [i - 0.32, i + 0.32], color=INK, lw=1.2)
    ax.axvline(0, color=ORANGE, lw=1.6)
    ax.text(0.04, -0.75, t("lid fully open"), color=MUTED, fontsize=8, va="center")
    ax.set_yticks(range(len(short)), [t(x) for x in short], fontsize=8)
    ax.set_ylim(len(short) - 0.5, -1.1)
    ax.set_xlim(left=-0.15)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_xlabel(t("seconds from the fully open lid to the servo opening (bar = median)"))
    save(fig, "fig6-e2-gap.png")

    # E3 recovery times, one dot per event
    rec = grouped(rows("e3_recovery.csv"), "scenario")
    fig, ax = plt.subplots(figsize=(6.6, 2.2))
    for i, (sc, part) in enumerate(rec.items()):
        v = num(r["recovery_s"] for r in part)
        for j, x in enumerate(sorted(v)):
            ax.plot(x, i + ((j % 3) - 1) * 0.1, "o", ms=4, color=BLUE, mec="white", mew=0.4)
        ax.plot([percentile(v, 50)] * 2, [i - 0.3, i + 0.3], color=INK, lw=1.2)
    ax.set_yticks(range(len(rec)), [t(x) for x in rec], fontsize=8)
    ax.set_ylim(len(rec) - 0.5, -0.6)
    ax.set_xlim(left=0)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_xlabel(t("seconds (one dot per event, bar = median)"))
    save(fig, "fig7-e3-recovery.png")

    # E4 runs in which a replayed webhook was recorded more than once
    names = ["W2 same webhook 5 times in sequence", "W3 same webhook 5 times at once (record exists)",
             "W4 same webhook 5 times at once (no record yet)", "W5 webhook retried after a service restart"]
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.7), sharey=True)
    for ax, key, title in ((axes[0], "runs_dup_records", "Money recorded twice"), (axes[1], "runs_dup_events", "Completion event sent twice")):
        for i, n in enumerate(names):
            for d, (variant, colour) in enumerate(COLOUR3):
                x = S["e4"][variant][n][key]
                y = i + (d - 1) * 0.27
                ax.barh(y, x, height=0.23, color=colour, label=t(variant) if i == 0 else None)
                ax.text(x + 0.5, y, str(x), va="center", fontsize=8, color=INK)
        ax.set_title(t(title))
        ax.set_xlim(0, 34)
        ax.set_xticks([0, 10, 20, 30])
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.set_xlabel(t("runs of 30"))
    axes[0].set_yticks(range(len(names)), [t(x) for x in ("W2 in sequence", "W3 at once, record exists", "W4 at once, no record", "W5 after restart")], fontsize=8)
    axes[0].set_ylim(len(names) - 0.4, -0.6)
    axes[1].legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    save(fig, "fig8-e4-duplicates.png")

    # field record of CAB-TU01
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    for r in rows("field_cab_tu01.csv"):
        n, v = int(r["n"]), r["request_to_opened_s"]
        if v == "":
            ax.plot(n, 0, marker="x", color=ORANGE, ms=6, mew=1.6)
            continue
        ok = r["confirmation"] != ""
        ax.plot(n, float(v), marker="o" if ok else "s", color=BLUE if ok else ORANGE, ms=5, mec="white", mew=0.5)
    ax.axvline(6.5, color="#9a9a9a", lw=1, ls=(0, (4, 3)))
    ax.text(6.8, 84, t("controller update, 4 Nov 2026"), fontsize=8, color=MUTED, va="top")
    ax.plot([], [], "o", color=BLUE, label=t("opened, STEP_COUNT confirmation"))
    ax.plot([], [], "s", color=ORANGE, label=t("reported open, no confirmation"))
    ax.plot([], [], "x", color=ORANGE, mew=1.6, label=t("failed, session closed"))
    ax.legend(frameon=False, fontsize=8, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handletextpad=0.3, columnspacing=1.2)
    ax.set_ylim(-4, 88)
    ax.set_xlabel(t("lid session on CAB-TU01 (24 Oct to 29 Nov 2026)"))
    ax.set_ylabel(t("open request to\n'lid open' (s)"))
    ax.set_xlim(0, 30)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    save(fig, "fig10-field.png")


draw("en")
draw("vi")
print("summary.json and charts written")
