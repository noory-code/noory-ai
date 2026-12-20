"""Summarize cards.json into group tables. Usage: python3 -I summarize.py cards.json"""
import json
import statistics
import sys
from datetime import date

cards = json.load(open(sys.argv[1], encoding="utf-8"))
WINDOW = ("2026-10-31", "2026-12-16")  # first to last cloud card


def days(span):
    if not span:
        return None
    a, b = (date.fromisoformat(x) for x in span)
    return (b - a).days


def summarize(name, rows):
    n = len(rows)
    if not n:
        return
    disp = {}
    for r in rows:
        disp[r["terminal_disposition"] or r["status"]] = disp.get(r["terminal_disposition"] or r["status"], 0) + 1
    reviewed = [r for r in rows if r["review_lines"]]
    rejected_cards = [r for r in reviewed if "rejected" in r["review_lines"]]
    rejected_rounds = sum(r["review_lines"].count("rejected") for r in reviewed)
    loaded = [r for r in rows if r["load"]]
    multi = [r for r in loaded if int(r["load"][-1][0]) > 1]
    fail_rounds = sum(int(r["load"][-1][1]) for r in loaded)
    reports = [r for r in rows if r["reports_crossing"]]
    tagged = [r for r in rows if r["has_scope"] and r["touched_outside_stage"]]
    crossed = [r for r in tagged if r["crossing_files"]]
    silent = [r for r in tagged if r["unmentioned_crossing"]]
    spans = [d for d in (days(r["commit_span"]) for r in rows) if d is not None]

    def pct(a, b):
        return f"{a}/{b} ({round(100 * a / b)}%)" if b else "—"

    print(f"\n## {name}: {n} cards")
    print("dispositions:", dict(sorted(disp.items(), key=lambda kv: -kv[1])))
    print("close review: cards with a review line", len(reviewed), "| cards rejected at least once", pct(len(rejected_cards), len(reviewed)),
          "| rejected rounds per reviewed card", round(rejected_rounds / len(reviewed), 2) if reviewed else "—")
    print("load at close: cards with the line", len(loaded), "| more than one attempt", pct(len(multi), len(loaded)),
          "| review FAIL rounds per card", round(fail_rounds / len(loaded), 2) if loaded else "—")
    print("card text says it crossed scope:", pct(len(reports), n))
    print("cards whose tagged commits touch files outside .stage:", len(tagged),
          "| touched a file outside scope", pct(len(crossed), len(tagged)),
          "| touched an outside file the card never names", pct(len(silent), len(tagged)))
    print("commit span days: median", statistics.median(spans) if spans else "—", "| mean", round(statistics.mean(spans), 1) if spans else "—", "| n", len(spans))
    return {"silent": [r["id"] for r in silent], "crossed": [r["id"] for r in crossed]}


groups = {}
for r in cards:
    groups.setdefault((r["group"], r["venue"]), []).append(r)

for key in sorted(groups):
    summarize(f"{key[0]} / venue {key[1] or '-'}", groups[key])

print("\n# Same window", WINDOW, "venue claude")
inwin = [r for r in cards if r["venue"] == "claude" and WINDOW[0] <= r["first_date"] <= WINDOW[1]]
out = {}
for g in ("cloud (no B1)", "local after B1"):
    out[g] = summarize(f"{g} (window)", [r for r in inwin if r["group"] == g])
print(json.dumps(out, ensure_ascii=False))
