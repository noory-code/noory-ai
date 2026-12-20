import json,re,sys
from pathlib import Path
root=Path(sys.argv[1]); cards=json.load(open(sys.argv[2]))
W=("2026-10-31","2026-12-16")
none_re=re.compile(r"no (path|file)s? outside|nothing outside|범위 밖(은|으로)? (없|바꾸지|건드리지)|outside the card'?s? scope: none",re.I)
yes_re=re.compile(r"(changed|touched|edited|wrote) outside the card'?s? scope|outside the card'?s? scope:|범위 밖[^\n]{0,40}(고쳤|바꿨|수정|건드렸|썼)",re.I)
rep_re=re.compile(r"### Executor report|Executor report at close|Decisions made:")
for g in ("cloud (no B1)","local after B1"):
    rows=[c for c in cards if c['group']==g and c['venue']=='claude' and W[0]<=c['first_date']<=W[1] and c['scale']=='story']
    has_rep=yes=no=0
    for c in rows:
        f=next(root.rglob(f"{c['id']}/_story.md"),None)
        t=f.read_text() if f else ""
        if rep_re.search(t): has_rep+=1
        if yes_re.search(t): yes+=1
        elif none_re.search(t): no+=1
    print(g,"stories",len(rows),"with executor report",has_rep,"says it crossed",yes,"says it did not cross",no,"silent on scope",len(rows)-yes-no)
