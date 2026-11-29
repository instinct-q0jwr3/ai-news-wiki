#!/usr/bin/env python3
"""Spanish translation helpers: staleness hash and stamping.

A translation lives at wiki_es/<same path as wiki/>.md and starts with
`<!-- en-sha: HASH -->`. HASH is computed from the English page body, ignoring the
_type/created/updated metadata line and the generated 'Related pages' section, so it
only changes when the translatable text changes.
Usage: python3 scripts/i18n.py stamp wiki/summaries/<id>.md   (rewrites the hash line)
       python3 scripts/i18n.py status                         (counts)"""
import hashlib,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; WIKI=ROOT/'wiki'; WIKI_ES=ROOT/'wiki_es'
def body_of(text):
    out=[]
    for line in text.splitlines():
        if line.startswith('## Related pages'): break
        if line.startswith('_type:') or line.startswith('<!--'): continue
        out.append(line)
    return re.sub(r'\s+',' ',' '.join(out)).strip()
def en_sha(text): return hashlib.sha1(body_of(text).encode()).hexdigest()[:10]
def stamp(en_path):
    en=Path(en_path).resolve(); es=WIKI_ES/en.relative_to(WIKI)
    t=es.read_text(); t=re.sub(r'^<!--\s*en-sha:.*?-->\n','',t)
    es.write_text(f'<!-- en-sha: {en_sha(en.read_text())} -->\n'+t)
if __name__=='__main__':
    if sys.argv[1]=='stamp':
        for a in sys.argv[2:]: stamp(a)
    elif sys.argv[1]=='status':
        n=len(list(WIKI_ES.rglob('*.md'))); print('translated pages:',n)

def links_of(text):
    return sorted(re.findall(r'\]\(([^)]+)\)',text))
def bullets_of(text):
    return sum(1 for l in text.splitlines() if l.startswith('- '))
def check_es_pair(en_text,es_text):
    """Return a list of problems for a Spanish page against its English original."""
    probs=[]
    if not re.match(r'<!--\s*en-sha:\s*\w+\s*-->',es_text): probs.append('missing en-sha stamp')
    en_b=en_text.split('## Related pages')[0]; es_b=es_text.split('## Páginas relacionadas')[0]
    if links_of(en_b)!=links_of(es_b): probs.append('link targets differ from the English page')
    if bullets_of(en_b)!=bullets_of(es_b): probs.append('bullet count differs from the English page')
    if not re.search(r'^# \S',es_text,re.M): probs.append('missing title')
    return probs
