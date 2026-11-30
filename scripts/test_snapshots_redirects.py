#!/usr/bin/env python3
"""Regression guard (data-level, post-derive): a sandbox rebuild once dropped an
uncommitted snapshot and derive silently lost 5 stories, and derive's redirect
rebuild dropped a historical redirect. Fail loudly if either shape returns.

Checks:
1. derive.py still carries the redirect-preservation logic (generator fix).
2. Every summary page created in the last 7 days resolves: its id appears in a
   snapshot from the last 7 days or as a redirect source/target.
3. Every redirect target has a summary page; the historical anchor redirect
   abdec825508b -> a30e04614022 is still recorded.
Run after derive.py; exits non-zero on any failure."""
import json,re,sys,pathlib,datetime
ROOT=pathlib.Path(__file__).resolve().parent.parent
fails=[]

# 1. generator fix present
src=(ROOT/'scripts'/'derive.py').read_text()
if 'Preserve pre-existing redirects' not in src:
    fails.append('derive.py lost the redirect-preservation logic')

# 2. recent summaries resolve in recent snapshots or redirects
today=datetime.date.today()
cut=(today-datetime.timedelta(days=7)).strftime('%Y%m%d')
snap_ids=set()
for p in (ROOT/'raw'/'snapshots').glob('*.json'):
    if p.stem[:8]<cut: continue
    try:
        for it in json.loads(p.read_text()).get('items',[]):
            if it.get('id'): snap_ids.add(it['id'])
    except Exception as e:
        fails.append(f'snapshot {p.name}: unreadable ({e})')
red=json.loads((ROOT/'raw'/'redirects.json').read_text())
red_from={r['from'] for r in red}; red_to={r['to'] for r in red}
recent=0
for p in (ROOT/'wiki'/'summaries').glob('*.md'):
    m=re.search(r'created: (\d{4})-(\d\d)-(\d\d)',p.read_text()[:400])
    if not m: continue
    if ''.join(m.groups())<cut: continue
    recent+=1
    sid=p.stem
    if sid not in snap_ids and sid not in red_from and sid not in red_to:
        fails.append(f'summary {sid} (created {"-".join(m.groups())}) not in any recent snapshot or redirect')

# 3. redirects sane + historical anchor
for r in red:
    if not (ROOT/'wiki'/'summaries'/f"{r['to']}.md").exists():
        fails.append(f"redirect target {r['to']} (from {r['from']}) has no summary page")
anchor={'from':'abdec825508b','to':'a30e04614022'}
if not any(r['from']==anchor['from'] and r['to']==anchor['to'] for r in red):
    fails.append('historical redirect abdec825508b -> a30e04614022 missing from raw/redirects.json')

if fails:
    print('SNAPSHOTS/REDIRECTS FAIL'); [print(' ',f) for f in fails[:30]]; sys.exit(1)
print(f'snapshots/redirects ok: {len(snap_ids)} recent ids, {recent} recent summaries, {len(red)} redirects')
