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
def valid_card_title(title):
    return (isinstance(title, str) and bool(title.strip())
            and not re.search(r'[\r\n]|<!--|-->|\ben-sha\s*:', title, re.I))
def markdown_h1(text):
    """Read the first real level-one heading, not a translation stamp."""
    clean=re.sub(r'<!--.*?-->', '', text, flags=re.S)
    for line in clean.splitlines():
        if line.startswith('# ') and valid_card_title(line[2:]):
            return line[2:].strip()
    return ''
def signal_display_title(override, localized_markdown, fallback):
    for value in (override, markdown_h1(localized_markdown or ''), fallback):
        if valid_card_title(value):
            return value.strip()
    raise ValueError('Signal selection has no valid story title')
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

# ---- Paragraph-level translation memory (daily / weekly digests) -------------------
# wiki_es/tm.json maps tm_key(English block) -> Spanish block. Digest pages are rebuilt
# every pass and mostly keep earlier paragraphs unchanged, so a block-level memory keeps
# the Spanish page current without re-translating the whole page each time.
import json
def tm_key(block): return hashlib.sha1(re.sub(r'\s+',' ',block).strip().encode()).hexdigest()[:12]
def tm_load():
    f=WIKI_ES/'tm.json'
    return json.loads(f.read_text()) if f.exists() else {}
def tm_blocks(text):
    """Translatable blocks of an English page: (line_index, kind, prefix, content)."""
    out=[]
    for n,line in enumerate(text.splitlines()):
        s=line.strip()
        if not s or s.startswith('_type:') or s.startswith('<!--') or re.fullmatch(r'(`[^`]+`\s*)+',s): continue
        m=re.match(r'^(#{1,6} |- )(.*)$',s)
        prefix,content=(m.group(1),m.group(2)) if m else ('',s)
        if not re.search(r'[A-Za-z]{3}',re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',content)): continue
        out.append((n,prefix,content))
    return out
RULES=[
 (r'^AI in the news - (\S+)$',lambda m:f'La IA en las noticias - {m.group(1)}'),
 (r'^Week (\S+)$',lambda m:f'Semana {m.group(1)}'),
 (r'^Updated: (`.*`)$',lambda m:f'Actualizado: {m.group(1)}'),
 (r'^Sources: (.*)\.$',lambda m:'Fuentes: '+m.group(1).replace(', and ',' y ').replace(' and ',' y ')+'.'),
 (r'^Digest drawn from (\d+) feed entries first observed on (\S+?)\. Each inline story link opens a generated summary with its original source\.$',lambda m:f'Resumen elaborado a partir de {m.group(1)} entradas de feeds observadas por primera vez el {m.group(2)}. Cada enlace de historia abre un resumen generado con su fuente original.'),
 (r'^Synthesis of (\d+) unique stories first observed in (\S+?)\. Each inline story link opens a generated summary with its original source\.$',lambda m:f'Síntesis de {m.group(1)} historias únicas observadas por primera vez en {m.group(2)}. Cada enlace de historia abre un resumen generado con su fuente original.'),
 (r'^(.+): (\d+) feed entries$',lambda m:f'{m.group(1)}: {m.group(2)} entradas de feeds'),
 (r'^_(\d+) feed entries processed this day\. Each briefing link opens the full story page; the complete list lives under Stories\._$',lambda m:f'_{m.group(1)} entradas de feeds procesadas este día. Cada enlace del resumen abre la página completa de la historia; la lista completa está en Historias._'),
 (r'^Concepts: (.*)$',lambda m:'Conceptos: '+m.group(1)),
 (r'^(Sources|Tensions and open debates|Coverage appendix)$',lambda m:{'Sources':'Fuentes','Tensions and open debates':'Tensiones y debates abiertos','Coverage appendix':'Apéndice de cobertura'}[m.group(1)]),
]
_prose=None
def _norm(t): return re.sub(r'\s+',' ',t).strip()
def _seed():
    global _prose
    if _prose is None:
        _prose=[]
        for f in (WIKI_ES/'summaries').glob('*.md') if (WIKI_ES/'summaries').exists() else []:
            en=WIKI/'summaries'/f.name
            if not en.exists(): continue
            def para(t,h):
                m=re.search(r'^## '+h+r'\n\n(.*?)\n\n',t,re.M|re.S); return _norm(m.group(1)) if m else ''
            e,x=para(en.read_text(),'Summary'),para(f.read_text(),'Resumen')
            if e and x: _prose.append((e,x))
    return _prose
def tm_apply(text,tm):
    lines=text.splitlines(); done=total=0
    for n,prefix,content in tm_blocks(text):
        total+=1
        es=tm.get(tm_key(content))
        if es is None:
            for pat,fn in RULES:
                m=re.match(pat,content.strip())
                if m: es=fn(m); break
        if es is None:
            c=_norm(content)
            for e,x in _seed():
                if c.startswith(e): es=x+c[len(e):].replace('[read more]','[leer más]'); break
        if es is not None: lines[n]=prefix+es; done+=1
    return '\n'.join(lines)+'\n',done,total
