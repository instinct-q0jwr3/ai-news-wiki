#!/usr/bin/env python3
"""Fail closed on regression of reviewed withdrawals, without logging the text."""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path
from editorial_safety import ALIASES, CACHE_WITHHELD, NOTES, ROOT, safe_receipt
from i18n import check_es_pair, en_sha

# These are broad, non-operational review terms, not a blocklist of topics.
# Only a known withdrawn fragment's fingerprint is rejected.
CUES = re.compile(r'\b(?:monitor\w*|vect[oa]r\w*|nanolit\w*|tunnel|t[uú]nel|kerberos|sandbox|payload|threshold|training|preentrenamiento|parallel\w*|paralel\w*|authentication|autenticaci[oó]n|holdout|coordinates|coordenadas|bypass\w*|elud\w*|operativ\w*|attack\w*|ataqu\w*)\b', re.I)
URL = re.compile(r'https?://[^\s"<>\)\]\\]+', re.I)


def fingerprint(s):
    return hashlib.sha256(s.encode()).hexdigest()


def fragments(text):
    """Yield normalized windows around review cues, not surrounding prose."""
    for m in CUES.finditer(text):
        tail = ' '.join(re.findall(r'[\w.-]+', text[m.start():m.start()+220].lower())[:12])
        if len(tail.split()) == 12:
            yield tail
    yield from (m.group().rstrip('.,;') for m in URL.finditer(text))


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, list):
        for v in o: yield from strings(v)
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)


def checked_text(path):
    t = path.read_text()
    if path.suffix == '.html':
        return html.unescape(re.sub(r'<[^>]+>', ' ', t)) + '\n' + html.unescape(t)
    if path.suffix == '.json':
        return '\n'.join(strings(json.loads(t)))
    return t


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--stage', choices=('inputs','site'), required=True); args=ap.parse_args()
    pins=json.loads((ROOT/'config/editorial-withdrawal-fingerprints.json').read_text()); blocked=set(pins)
    failures=set()
    if args.stage=='inputs':
        for sid in CACHE_WITHHELD:
            p=ROOT/'raw'/'cache'/'sources'/(sid+'.json')
            if p.exists(): failures.add(p)
        for p in (ROOT/'raw'/'snapshots').glob('*.json'):
            if any(safe_receipt(row)!=row for row in json.loads(p.read_text())['items']): failures.add(p)
        for sid, (_en,_es,prose,_) in NOTES.items():
            p=ROOT/'raw'/'llm'/(sid+'.json'); d=json.loads(p.read_text())
            if d.get('prose')!=prose or d.get('highlights')!=[]: failures.add(p)
        paths=[*ROOT.glob('raw/llm/*.json'), *ROOT.glob('wiki_es/**/*.md'), *ROOT.glob('wiki_es/*.json')]
    else:
        for sid, (title,es_title,prose,es_prose) in NOTES.items():
            en=ROOT/'wiki'/'summaries'/(sid+'.md'); es=ROOT/'wiki_es'/'summaries'/en.name
            a,b=en.read_text(),es.read_text()
            if f'# {title}\n' not in a or f'## Summary\n\n{prose}\n\n' not in a: failures.add(en)
            if f'# {es_title}\n' not in b or f'## Resumen\n\n{es_prose}\n\n' not in b or f'en-sha: {en_sha(a)}' not in b or check_es_pair(a,b): failures.add(es)
            for lang,note in (('',prose),('es',es_prose)):
                p=ROOT/'docs'/lang/'summaries'/(sid+'.html')
                if note not in checked_text(p): failures.add(p)
        for lang in ('','es'):
            for sid,target in ALIASES.items():
                p=ROOT/'docs'/lang/'summaries'/(sid+'.html')
                if f'url={target}.html' not in p.read_text(): failures.add(p)
        paths=[*ROOT.glob('wiki/**/*.md'), *ROOT.glob('wiki/*.json'), *ROOT.glob('docs/**/*.html'), *ROOT.glob('docs/**/search-index.json')]
    for p in paths:
        if p.name in ('log.md','log.html'): continue
        if any(fingerprint(f) in blocked for f in fragments(checked_text(p))): failures.add(p)
    if failures:
        for p in sorted(failures): print('Editorial safety review needed:', p.relative_to(ROOT))
        raise SystemExit(1)
    print(f'Editorial safety ({args.stage}): {len(paths)} copies checked; {len(NOTES)} notes tracked')


if __name__=='__main__': main()
