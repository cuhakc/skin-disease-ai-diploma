"""Progress against the PA2 plan: PV, EV, AC, variances, velocity and burndown.

    python scripts/progress_metrics.py --date 2026-12-30 [--chart docs/mtr/burndown.png]

Inputs: docs/pa2/effort-estimate.csv (plan) and docs/mtr/progress-log.csv (facts).
Log columns: date, item, person, hours, done (yes on the day the item meets its acceptance).
Rules: hours are the unit; an item earns its full estimate only when done (0/100 rule);
planned value grows evenly over the calendar days of the sprint of the item.
"""

import argparse
import csv
import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = dt.date
SPRINTS = {1: (D(2026, 12, 28), D(2027, 1, 10)), 2: (D(2027, 1, 11), D(2027, 1, 24)),
           3: (D(2027, 1, 25), D(2027, 2, 7)), 4: (D(2027, 2, 8), D(2027, 2, 21)),
           5: (D(2027, 2, 22), D(2027, 3, 7)), 6: (D(2027, 3, 8), D(2027, 3, 14))}
RATE = 3000  # KZT per hour, planning assumption from PA2


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load():
    sprint = {r["ID"]: r["Sprint"] for r in read(ROOT / "docs/pa2/backlog.csv")}
    items = {}
    for r in read(ROOT / "docs/pa2/effort-estimate.csv"):
        s = sprint[r["ID"]]
        items[r["ID"]] = (float(r["E (h)"]), 6 if s.startswith("Closing") else int(s.split()[1]))
    log = [r for r in read(ROOT / "docs/mtr/progress-log.csv") if r["date"].strip()]
    for r in log:
        if r["item"] not in items:
            raise SystemExit(f"unknown item in the log: {r['item']}")
    return items, log


def planned(items, day):
    total = 0.0
    for e, s in items.values():
        a, b = SPRINTS[s]
        total += e * min(max((day - a).days + 1, 0) / ((b - a).days + 1), 1)
    return total


def facts(items, log, day):
    rows = [r for r in log if D.fromisoformat(r["date"]) <= day]
    done = {r["item"] for r in rows if r["done"].strip().lower() == "yes"}
    return sum(items[i][0] for i in done), sum(float(r["hours"] or 0) for r in rows), sorted(done)


def metrics(items, log, day):
    bac = sum(e for e, _ in items.values())
    pv = planned(items, day)
    ev, ac, done = facts(items, log, day)
    weeks = max(((day - SPRINTS[1][0]).days + 1) / 7, 0)
    return {"BAC": bac, "PV": pv, "EV": ev, "AC": ac, "SV": ev - pv, "CV": ev - ac,
            "SPI": ev / pv if pv else None, "CPI": ev / ac if ac else None,
            "velocity": ev / weeks if weeks else None, "remaining": bac - ev, "done": done}


def chart(items, log, day, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt

    start, end = SPRINTS[1][0], SPRINTS[6][1]
    bac = sum(e for e, _ in items.values())
    days = [start - dt.timedelta(1) + dt.timedelta(i) for i in range((end - start).days + 2)]
    fig, ax = plt.subplots(figsize=(9, 3.9))
    ax.plot(days, [bac - planned(items, x) for x in days], color="#7F7F7F", ls="--", lw=1.8,
            label="Planned remaining")
    first = min([start - dt.timedelta(1), *(D.fromisoformat(r["date"]) for r in log), day])
    real = [first + dt.timedelta(i) for i in range((min(day, end) - first).days + 1)]
    ax.step(real, [bac - facts(items, log, x)[0] for x in real], where="post", color="#2F5597",
            lw=2.4, label="Actual remaining")
    ax.plot([day], [bac - facts(items, log, day)[0]], "o", color="#2F5597", ms=6)
    for n, (a, _) in SPRINTS.items():
        ax.axvline(a, color="#D9D9D9", lw=.8, zorder=0)
        ax.text(a + dt.timedelta(1), bac * 1.06, "Closing" if n == 6 else f"Sprint {n}",
                fontsize=8.5, color="#595959")
    ax.set_ylim(0, bac * 1.13)
    ax.set_xlim(first - dt.timedelta(1), end + dt.timedelta(1))
    ax.set_ylabel("Remaining work, hours")
    ax.xaxis.set_major_locator(md.WeekdayLocator(byweekday=0, interval=2))
    ax.xaxis.set_major_formatter(md.DateFormatter("%d %b"))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(path, dpi=170)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", type=D.fromisoformat, default=D.today())
    ap.add_argument("--chart", type=Path)
    a = ap.parse_args()
    items, log = load()
    m = metrics(items, log, a.date)
    print(f"Status on {a.date}")
    for k in ("BAC", "PV", "EV", "AC", "SV", "CV", "remaining"):
        print(f"  {k:10} {m[k]:8.1f} h   {m[k] * RATE:12,.0f} KZT")
    for k in ("SPI", "CPI", "velocity"):
        value = "     n/a" if m[k] is None else f"{m[k]:8.2f}"
        print(f"  {k:10} {value}" + (" h/week" if k == "velocity" else ""))
    print("  done:", ", ".join(m["done"]) or "none")
    if a.chart:
        chart(items, log, a.date, a.chart)


if __name__ == "__main__":
    main()
