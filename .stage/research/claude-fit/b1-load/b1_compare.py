"""Compare Stage cards that ran with and without the B1 per-call purpose context.

Usage: python3 -I b1_compare.py <repo_root> <out_json>
"""
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
B1_SHA = "0f84289c"  # commit that added the per-call purpose context (2026-07-31)

IGNORED = re.compile(r"(^|/)CHANGELOG\.md$|/\.(claude|codex|antigravity)-plugin/plugin\.json$|^\.claude-plugin/|^\.agents/plugins/")

CROSS_PHRASES = re.compile(
    r"outside (the )?(card('s)? )?scope|out-of-scope|scope crossing|crossed (the )?scope|"
    r"범위 밖|범위를 넘|changed outside",
    re.I,
)


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    out = {}
    if not m:
        return out
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" ") and not line.startswith("-"):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


# first date each card file appeared
first_date = {}
cur = None
order = {sha: i for i, sha in enumerate(git("rev-list", "--topo-order", "--reverse", "HEAD").split())}
B1_INDEX = next(i for sha, i in order.items() if sha.startswith(B1_SHA))
first_index = {}
for line in git("log", "--reverse", "--diff-filter=A", "--name-only", "--format=@%ad %H", "--date=short",
                "--", ".stage").splitlines():
    if line.startswith("@"):
        cur, cur_sha = line[1:].split()
        continue
    m = re.search(r"(W-\d{8})", line)
    if m and m.group(1) not in first_date:
        first_date[m.group(1)] = cur
        first_index[m.group(1)] = order.get(cur_sha)

# commits mentioning card ids, with changed files
raw = git("log", "--no-merges", "--format=%x01%H%x02%ad%x02%B%x03", "--date=short", "--name-only")
commits_by_card = defaultdict(list)
for chunk in raw.split("\x01")[1:]:
    head, _, files = chunk.partition("\x03")
    sha, date, body = head.split("\x02", 2)
    subject = body.splitlines()[0] if body else ""
    ids = set(re.findall(r"W-\d{8}", body))
    if len(ids) != 1 or re.search(r"\brelease\b", subject, re.I):
        continue  # attribute a commit only when its message names one card and is not a release
    flist = [f for f in files.strip().splitlines() if f and not IGNORED.search(f)]
    for i in ids:
        commits_by_card[i].append({"sha": sha[:8], "date": date, "files": flist, "index": order.get(sha)})


def in_scope(path, scope):
    for s in scope:
        s = s.strip().rstrip("/")
        if not s:
            continue
        if path == s or path.startswith(s + "/"):
            return True
        if any(ch in s for ch in "*?") and re.fullmatch(s.replace(".", r"\.").replace("*", ".*").replace("?", "."), path):
            return True
    return False


cards = []
for base in [ROOT / ".stage/official/work/archive/items", ROOT / ".stage/work/current"]:
    for f in sorted(base.rglob("*.md")):
        text = f.read_text(encoding="utf-8", errors="replace")
        fm = frontmatter(text)
        cid = fm.get("id", "")
        if not cid.startswith("W-") or cid == "W-00000000":
            continue
        scale = f.stem.lstrip("_")
        if scale.startswith("W-"):
            scale = "action"
        if scale == "template":
            continue
        env = fm.get("environment", "")
        venue = fm.get("venue", "")
        date = first_date.get(cid, "")
        idx = first_index.get(cid)
        mentioned = sorted((c["index"], c["date"]) for c in commits_by_card.get(cid, []) if c["index"] is not None)
        if mentioned and (idx is None or mentioned[0][0] < idx):
            idx, date = mentioned[0]
        reviews = re.findall(r"^- Review at close (\d{4}-\d{2}-\d{2})[^:]*: (\w+)", text, re.M)
        loads = re.findall(
            r"^- Load at close [\d-]+: attempts (\d+), review FAIL rounds (\d+), repeated findings (\w+), "
            r"driver rounds (\d+), driver failures (\d+)", text, re.M)
        scope = [s for s in fm.get("scope", "").split(",") if s.strip()]
        # files changed by commits that name this card, outside .stage
        touched = set()
        for c in commits_by_card.get(cid, []):
            for p in c["files"]:
                if not p.startswith(".stage/"):
                    touched.add(p)
        crossing = sorted(p for p in touched if scope and not in_scope(p, scope))
        unmentioned = [p for p in crossing if p not in text and Path(p).name not in text]
        dates = sorted(c["date"] for c in commits_by_card.get(cid, []))
        if env == "cloud":
            group = "cloud (no B1)"
        elif idx is not None and idx > B1_INDEX:
            group = "local after B1"
        elif idx is not None:
            group = "local before B1"
        else:
            group = "unknown"
        cards.append({
            "id": cid, "scale": scale, "kind": fm.get("kind", ""), "venue": venue, "environment": env,
            "group": group, "first_date": date, "status": fm.get("status", ""),
            "terminal_disposition": fm.get("terminal_disposition", ""), "review": fm.get("review", ""),
            "milestone": fm.get("milestone", ""),
            "review_lines": [v for _, v in reviews],
            "load": [list(map(lambda x: x, l)) for l in loads],
            "reports_crossing": bool(CROSS_PHRASES.search(text)),
            "has_scope": bool(scope), "tagged_commits": len(commits_by_card.get(cid, [])),
            "touched_outside_stage": len(touched), "crossing_files": crossing, "unmentioned_crossing": unmentioned,
            "commit_span": [dates[0], dates[-1]] if dates else [],
        })

OUT.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(cards), "cards")
