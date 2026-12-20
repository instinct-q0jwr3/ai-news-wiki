#!/usr/bin/env python3
"""Build a dependency-free GitHub Pages site from wiki Markdown."""
from __future__ import annotations
import html,json,re,shutil,time,sys

from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
ROOT=Path(__file__).resolve().parents[1]; WIKI=ROOT/'wiki'; OUT=ROOT/'docs'
SIGNAL_LABEL='Signal'  # menu name, change here
LANG='en'; WIKI_ES=ROOT/'wiki_es'
import hashlib
MONTHS_ES=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic']
ES={'Signal':'Señal','Daily':'Diario','Weekly':'Semanal','Stories':'Historias','Entities':'Entidades','Concepts':'Conceptos','Feeds':'Fuentes',
 'Search the wiki…':'Buscar en la wiki…','Search':'Buscar','AI News Wiki · Sources linked in every entry':'AI News Wiki · Fuentes enlazadas en cada entrada',
 'new':'nuevo','upd':'act.','Library':'Biblioteca','Added in the latest update':'Añadido en la última actualización','No results':'Sin resultados',
 'Original source is behind a paywall':'La fuente original está tras un muro de pago',
 'Original source could not be fully read':'No se pudo leer la fuente original completa',
 'story':'historia','entity':'entidad','concept':'concepto','organization':'organización','product':'producto','synthesis':'síntesis','daily':'diario','weekly':'semanal',
 'Previous day':'Día anterior','Next day':'Día siguiente',
 'Models':'Modelos','Research':'Investigación','Safety':'Seguridad','Security':'Ciberseguridad','Business':'Negocio','Engineering':'Ingeniería','Agents':'Agentes','Evaluation':'Evaluación','Policy':'Política','Products':'Productos','Governance':'Gobernanza','Industry':'Industria','Science':'Ciencia','Trust':'Confianza','Infrastructure':'Infraestructura','Society':'Sociedad','Hardware':'Hardware','Compute':'Cómputo','Open models':'Modelos abiertos','Culture':'Cultura','Regulation':'Regulación','Economics':'Economía','Privacy':'Privacidad','Work':'Trabajo','Tools':'Herramientas','Media':'Medios','Education':'Educación','Robotics':'Robótica','Government':'Gobierno','Health':'Salud','Labor':'Empleo','Alignment':'Alineamiento','Mathematics':'Matemáticas','Climate':'Clima','Enterprise':'Empresa','Data':'Datos','Inference':'Inferencia'}
def L(es,en): return es if LANG=='es' else en
def T(k): return ES.get(k,k) if LANG=='es' else k
from i18n import en_sha, signal_display_title, valid_card_title
def es_path(p):
    return WIKI_ES/p.relative_to(WIKI)
def es_text(p):
    """Spanish markdown for wiki page p if it exists, else None."""
    f=es_path(p)
    return f.read_text() if f.exists() else None
def es_stale(p):
    t=es_text(p)
    if t is None: return False
    m=re.match(r'<!--\s*en-sha:\s*(\w+)',t)
    return not m or m.group(1)!=en_sha(p.read_text())
def tp(p):
    if LANG=='es':
        t=es_text(p)
        if t:
            for line in t.splitlines():
                if line.startswith('# '): return line[2:].strip()
    return title_of(p)
LABELS={'daily':'Daily','weekly':'Weekly','summaries':'Stories','entities':'Entities','concepts':'Concepts'}

def last_pass():
    """Timestamp of the latest fetch pass (newest snapshot), in Europe/Madrid."""
    import datetime
    from zoneinfo import ZoneInfo
    snaps=sorted((ROOT/'raw'/'snapshots').glob('*.json'))
    if not snaps: return ''
    try:
        dt=datetime.datetime.fromisoformat(json.loads(snaps[-1].read_text()).get('generated_at',''))
        return dt.astimezone(ZoneInfo('Europe/Madrid')).strftime('%d %b %Y, %H:%M %Z')
    except Exception: return ''

NEW_BADGE='<span class="new-badge" title="Added in the latest update">new</span>'
def set_badge():
    global NEW_BADGE
    NEW_BADGE=f'<span class="new-badge" title="{T("Added in the latest update")}">{T("new")}</span>'
def inline(s):
    s=html.escape(s,quote=False)
    s=s.replace('{new}',NEW_BADGE)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'\[([^]]+)\]\(([^)]+)\)',lambda m:f'<a href="{href(m.group(2))}">{m.group(1)}</a>',s)
    return s

def href(u):
    if re.match(r'https?://',u): return html.escape(u,quote=True)
    u=u.replace('.md','.html'); return html.escape(u,quote=True)

def render_md(text):
    out=[]; in_list=False
    for raw in text.splitlines():
        line=raw.strip()
        if line.startswith('<!--'): continue
        if re.fullmatch(r'(`[^`]+`\s*)+',line): continue
        if line.startswith('#'):
            if in_list: out.append('</ul>'); in_list=False
            level=len(line)-len(line.lstrip('#')); htxt=line[level:].strip()
            anchor=f' id="{slugify(htxt)}"' if level>=2 else ''
            out.append(f'<h{level}{anchor}>{inline(htxt)}</h{level}>')
        elif line.startswith('- '):
            if not in_list: out.append('<ul>'); in_list=True
            out.append(f'<li>{inline(line[2:])}</li>')
        elif not line:
            if in_list: out.append('</ul>'); in_list=False
        elif line.startswith('_') and line.endswith('_'): out.append(f'<p class="meta">{inline(meta_es(line[1:-1]) if LANG=="es" else line[1:-1])}</p>')
        else: out.append(f'<p>{inline(line)}</p>')
    if in_list: out.append('</ul>')
    return '\n'.join(out)

META_ES={'news-summary':'resumen de noticia','entity':'entidad','concept':'concepto','organization':'organización','product':'producto','synthesis':'síntesis','daily-digest':'resumen diario','weekly-digest':'resumen semanal','high':'alta','medium':'media','low':'baja'}
def meta_es(t):
    m=re.match(r'^type:\s*(.+?)\s*·\s*created:\s*(\S+)\s*·\s*updated:\s*(\S+)\s*·\s*confidence:\s*(\S+)$',t)
    if not m: return t
    ty,c,u,cf=m.groups()
    return f"tipo: {META_ES.get(ty,ty)} · creado: {c} · actualizado: {u} · confianza: {META_ES.get(cf,cf)}"

def title_of(p):
    for line in p.read_text().splitlines():
        if line.startswith('# '): return line[2:].strip()
    return p.stem.replace('-',' ').title()

def slugify(s):
    return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')

def meta_of(p):
    meta={'type':'','created':'','updated':'','confidence':'','tags':[]}
    for line in p.read_text().splitlines()[1:9]:
        s=line.strip()
        m=re.match(r'^_type:\s*(.+?)\s*·\s*created:\s*(\S+)\s*·\s*updated:\s*(\S+)\s*·\s*confidence:\s*(\S+)_$',s)
        if m:
            meta['type'],meta['created'],meta['updated'],meta['confidence']=m.groups(); continue
        if s and re.fullmatch(r'(`[^`]+`\s*)+',s):
            meta['tags']=re.findall(r'`([^`]+)`',s); continue
        m=re.match(r'^Sources:\s*(.+?)\.?$',s)
        if m and not meta['tags']:
            meta['tags']=[slugify(x) for x in re.split(r',|\sand\s',m.group(1)) if x.strip()]; continue
    if not meta['updated']:
        m=re.search(r'(\d{4}-\d{2}-\d{2})',p.stem) or re.search(r'(\d{4}-W\d{2})',p.stem)
        if m: meta['updated']=m.group(1)
    return meta

def _cats():
    f=WIKI/'source_status.json'
    return json.loads(f.read_text()) if f.exists() else {}
CATS=None
def mark_html(i):
    global CATS
    if CATS is None: CATS=_cats()
    c=CATS.get(i)
    if c=='paywall': return ' <span class="src-mark" title="'+T('Original source is behind a paywall')+'">\U0001F512</span>'
    if c in ('thin','unreadable','unknown'): return ' <span class="src-mark" title="'+T('Original source could not be fully read')+'">\u26A0</span>'
    return ''

def row_html(p,link,is_new=False,kind=None,state=False):
    m=meta_of(p)
    tags=' '.join(m['tags'])
    show_tags=[t for t in m['tags'] if t!=kind]
    kindcell=f'<span class="row-kind">{html.escape(T(kind))}</span>' if kind else ''
    if state and m['updated']:
        if m['created'] and m['created']==m['updated']:
            meta=f"{NEW_BADGE} {m['updated']}"
        else:
            meta=f"{T('upd')} {m['updated']}"
    else:
        meta=f"{T('upd')} {m['updated']}" if m['updated'] else ''
    badge=NEW_BADGE if is_new else ''
    lock=mark_html(p.stem) if p.parent.name=='summaries' else ''
    pend=''
    if LANG=='es' and es_text(p) is None: pend='<span class="row-pend" title="Traducción pendiente: se muestra en inglés">EN</span>'
    elif LANG=='es' and es_stale(p): pend='<span class="row-pend" title="Traducción desactualizada respecto al original en inglés">ES*</span>'
    return (f'<li class="row" data-tags="{html.escape(tags,quote=True)}">'
            f'<a class="row-title" href="{link}">{html.escape(tp(p))}</a>{badge}{kindcell}'
            f'<span class="row-meta">{meta}{lock}{pend}</span></li>')

FILTER_JS='''<script>
document.querySelectorAll('.filter-bar').forEach(function(bar){
  var list=bar.parentElement.querySelector('.row-list'); if(!list) return;
  bar.addEventListener('click',function(e){
    var b=e.target.closest('.chip'); if(!b) return;
    if(b.classList.contains('chip-more')){var ex=bar.classList.toggle('expanded');b.textContent=ex?'Show less':('+'+bar.dataset.more+' more');return;}
    bar.querySelectorAll('.chip').forEach(function(c){c.classList.toggle('active',c===b)});
    var t=b.dataset.tag;
    list.querySelectorAll('.row').forEach(function(r){
      r.style.display=(!t||r.dataset.tags.split(' ').indexOf(t)>=0)?'':'none';
    });
  });
});
</script>'''

FILTER_JS_GROUPS='''<script>
document.querySelectorAll('.filter-bar').forEach(function(bar){
  var scope=bar.parentElement; if(!scope) return;
  var groups=Array.prototype.slice.call(scope.querySelectorAll('.tree > details'));
  groups.forEach(function(g){g.dataset.init=g.open?'1':''});
  bar.addEventListener('click',function(e){
    var b=e.target.closest('.chip'); if(!b) return;
    if(b.classList.contains('chip-more')){var ex=bar.classList.toggle('expanded');b.textContent=ex?'Show less':('+'+bar.dataset.more+' more');return;}
    bar.querySelectorAll('.chip').forEach(function(c){c.classList.toggle('active',c===b)});
    var t=b.dataset.tag;
    scope.querySelectorAll('.row').forEach(function(r){
      r.style.display=(!t||r.dataset.tags.split(' ').indexOf(t)>=0)?'':'none';
    });
    groups.forEach(function(g){
      var any=Array.prototype.some.call(g.querySelectorAll('.row'),function(r){return r.style.display!=='none'});
      g.style.display=any?'':'none';
      g.open=t?any:g.dataset.init==='1';
    });
  });
});
</script>'''

VISIBLE_TAGS=6
def filter_bar(tagcount):
    return ''  # tag chips removed 2026-10-01 (user: tags are noise)
    if len(tagcount)<2: return ''
    items=tagcount.most_common()
    chips=''.join(f'<button class="chip{" chip-extra" if idx>=VISIBLE_TAGS else ""}" data-tag="{html.escape(t,quote=True)}">{html.escape(t)}<span>{c}</span></button>' for idx,(t,c) in enumerate(items))
    extra=len(items)-VISIBLE_TAGS
    more=f'<button class="chip chip-more" type="button">+{extra} more</button>' if extra>0 else ''
    dm=f' data-more="{extra}"' if extra>0 else ''
    return f'<div class="filter-bar"{dm}><button class="chip active" data-tag="">All</button>{chips}{more}</div>'

def pager_html(page,tpages):
    if tpages<=1: return ''
    parts=[]
    for i in range(1,tpages+1):
        if i==page: parts.append(f'<b>{i}</b>')
        else:
            h='index.html' if i==1 else f'page-{i}.html'
            parts.append(f'<a href="{h}">{i}</a>')
    return '<nav class="pager">'+''.join(parts)+'</nav>'


BUILD_V=str(int(time.time()))
NAV=[('signal',SIGNAL_LABEL),('daily','Daily'),('weekly','Weekly'),('summaries','Stories'),('entities','Entities'),('concepts','Concepts'),('feeds','Feeds')]
LANG_JS="""<script>(function(){var R=%s,D=%s;try{var root=new URL(R,location.href),path=location.pathname.slice(root.pathname.length),pref=localStorage.getItem('wikilang');
var en,es;if(D==='es'){es=location.href;en=new URL('../'+path,root).href}else{en=location.href;es=new URL('es/'+path,root).href}
document.querySelectorAll('.lang a').forEach(function(a){var l=a.dataset.l;a.href=l==='es'?es:en;a.addEventListener('click',function(){localStorage.setItem('wikilang',l)})});
if(pref&&pref!==D&&!/[?&]keep=1/.test(location.search)){location.replace(pref==='es'?es:en)}}catch(e){}})()</script>"""
def shell(title,content,rel='',search=False,section=''):
    nav=''.join(f'<a href="{rel}{k}/index.html"'+((' class="active" aria-current="page"') if k==section else '')+f'>{T(v)}</a>' for k,v in NAV)
    box='<div class="search-wrap"><input id="search" type="search" placeholder="'+T('Search the wiki…')+'" autocomplete="off"><div id="results"></div></div>' if search else '<a class="search-link" href="'+rel+'index.html#search">'+T('Search')+'</a>'
    lang=f'<div class="lang"><a data-l="en" href="{rel}{L("../","")}index.html"'+(' class="on"' if LANG=='en' else '')+'>EN</a><a data-l="es" href="'+rel+('index.html' if LANG=='es' else 'es/index.html')+'"'+(' class="on"' if LANG=='es' else '')+'>ES</a></div>'
    js=LANG_JS%(json.dumps(rel or './'),json.dumps(LANG))
    return f'''<!doctype html><html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} · AI Wiki</title><link rel="stylesheet" href="{rel}assets/style.css?v={BUILD_V}"></head><body><header><a class="brand" href="{rel}index.html"><span>AI</span> wiki</a><nav>{nav}</nav>{box}{lang}</header><main>{content}</main><footer>{T('AI News Wiki · Sources linked in every entry')}</footer>{'<script src="assets/search.js"></script>' if search else ''}{js}</body></html>'''

def section_list(name,files,limit=5,show_kind=False,state=False):
    name=T(name) if name in ES else name
    rows=[]
    for p in files[:limit]:
        rel=p.relative_to(WIKI).with_suffix('.html').as_posix()
        kind={'entities':'entity','concepts':'concept','daily':'daily','weekly':'weekly','summaries':'story'}.get(p.parent.name,p.parent.name) if show_kind else None
        rows.append(row_html(p,rel,kind=kind,state=state))
    return f'<section><div class="section-head"><h2>{name}</h2></div><ul class="row-list">'+''.join(rows)+'</ul></section>'

def load_new():
    f=WIKI/'new.json'
    if not f.exists(): return set(),[]
    try:
        d=json.loads(f.read_text())
        return {x['id'] for x in d.get('stories',[])},d.get('stories',[])
    except Exception: return set(),[]

def main():
    docs=ROOT/'docs'
    if docs.exists(): shutil.rmtree(docs)
    build('en',docs)
    build('es',docs/'es')

def _prog():
    if LANG!='es': return ''
    d,t=es_progress()
    return f'<p class="meta">Traducidas al español: <b>{d}</b> de <b>{t}</b> historias ({round(100*d/t) if t else 0}%). El resto se muestra en inglés con aviso.</p>'
PENDING_ES=0
def es_progress():
    sums=sorted((WIKI/'summaries').glob('*.md'))
    done=sum(1 for p in sums if es_text(p) is not None and not es_stale(p))
    return done,len(sums)

def build(lang,outdir):
    global LANG,OUT
    LANG=lang; OUT=outdir; set_badge()
    NEW_IDS,NEW_STORIES=load_new()
    (OUT/'assets').mkdir(parents=True)
    files=sorted(WIKI.rglob('*.md'))
    docs=[]
    for p in files:
        relpath=p.relative_to(WIKI).with_suffix('.html'); dest=OUT/relpath; dest.parent.mkdir(parents=True,exist_ok=True)
        rel='../'*len(relpath.parent.parts); text=p.read_text(); title=title_of(p); pending=False
        if LANG=='es':
            _t=es_text(p)
            if _t is not None:
                text=_t; title=tp(p); pending='stale' if es_stale(p) else False
            elif p.parent.name in ('daily','weekly'):
                from i18n import tm_apply,tm_load
                text,_d,_n=tm_apply(text,tm_load()); title=text.splitlines()[0][2:].strip() if text.startswith('# ') else title
                pending=False if _d>=_n else 'partial'; _prog_tm=(_d,_n)
            else: pending='missing'
        if p.name=='log.md':
            _l=text.split('\n'); _e=[l for l in _l if l.startswith('## ')]
            if len(_e)>50: text='\n'.join(_l[:3])+'\n'+'\n'.join(_e[-50:])+f'\n\n_Latest 50 of {len(_e)} entries._'
        sec=relpath.parts[0] if len(relpath.parts)>1 and relpath.parts[0] in dict(NAV) else ''
        banner=''
        if pending=='missing': banner='<p class="langnote">Traducción al español pendiente. Se muestra el original en inglés. <a href="__EN__">Ver el original</a></p>'
        elif pending=='stale': banner='<p class="langnote">Esta traducción es anterior a la última actualización del original en inglés y puede estar incompleta. <a href="__EN__">Ver el original</a></p>'
        if pending=='partial': banner=f'<p class="langnote">Traducción parcial: {_prog_tm[0]} de {_prog_tm[1]} bloques traducidos. El resto se muestra en inglés. <a href="__EN__">Ver el original</a></p>'
        if banner: banner=banner.replace('__EN__',rel+'../'+relpath.as_posix())
        body=render_md(text)
        if LANG=='es' and pending!='missing' and p.parent.name=='summaries' and title!=title_of(p):
            body=body.replace('</h1>',f'</h1>\n<p class="meta">Titular original: <i>{html.escape(title_of(p))}</i></p>',1)
        dest.write_text(shell(title,f'<article>{banner}{body}</article>',rel,section=sec))
        plain=re.sub(r'[#*_`\[\]()]',' ',text)
        if p.name=='log.md': continue
        docs.append({'title':title,'url':relpath.as_posix(),'text':re.sub(r'\s+',' ',plain)[:2400],'type':T(p.parent.name) if p.parent.name in ('daily','weekly') else p.parent.name,'pend':1 if pending=='missing' else 0})
    redir=ROOT/'raw'/'redirects.json'
    if redir.exists():
        for r in json.loads(redir.read_text()):
            target=OUT/'summaries'/f"{r['to']}.html"
            if not target.exists(): continue
            dest=OUT/'summaries'/f"{r['from']}.html"
            t=html.escape(r.get('title') or 'Story moved',quote=True)  # merged-story stub
            dest.write_text(f'<!DOCTYPE html><html lang="{LANG}"><head><meta charset="utf-8"><title>{t}</title><meta http-equiv="refresh" content="0; url={r["to"]}.html"><link rel="canonical" href="{r["to"]}.html"></head><body style="font-family:sans-serif;background:#0e0e10;color:#ddd;padding:2em"><p>{L("Esta historia se fusionó con su resumen principal:","This story was merged with its canonical summary:")} <a style="color:#7ec8ff" href="{r["to"]}.html">{t}</a>.</p></body></html>')
    for folder,label in LABELS.items():
        label=T(label)
        d=WIKI/folder
        if not d.exists(): continue
        arr=sorted(d.glob('*.md'),reverse=True)
        tagcount=Counter()
        for p in arr:
            for t in meta_of(p)['tags']: tagcount[t]+=1
        if folder=='summaries':
            groups={}
            for p in arr:
                m=meta_of(p); day=m['created'] or m['updated'] or 'undated'
                groups.setdefault(day,[]).append(p)
            days=sorted(groups,reverse=True)
            daypages=[days[i:i+7] for i in range(0,len(days),7)]
            for pi,chunk in enumerate(daypages,1):
                parts=[]
                for i,day in enumerate(chunk):
                    rows=''.join(row_html(p,f'{p.stem}.html',is_new=(p.stem in NEW_IDS)) for p in sorted(groups[day],key=lambda p:title_of(p)))
                    openattr=' open' if pi==1 and i<3 else ''
                    parts.append(f'<details class="ty"{openattr}><summary>{day}<span class="tc">{len(groups[day])} {L("historias","stories")}</span></summary><ul class="row-list tree-list" style="margin-left:32px">{rows}</ul></details>')
                pg=pager_html(pi,len(daypages))
                pinfo=(f'Página {pi} de {len(daypages)} \u00b7 ' if LANG=='es' else f'Page {pi} of {len(daypages)} \u00b7 ') if len(daypages)>1 else ''
                body=(f'<div class="page-title"><span class="eyebrow">{T("Library")}</span><h1>{label}</h1>'
                      f'<p>{pinfo}{len(arr)} '+('páginas mantenidas a partir del corpus, agrupadas por fecha de primera aparición.' if LANG=='es' else 'pages maintained from the corpus, grouped by first-seen date.')+'</p>'+_prog()+'</div>'
                      f'{filter_bar(tagcount)}<div class="tree">' + ''.join(parts) + f'</div>{pg}{FILTER_JS_GROUPS}')
                (OUT/folder/('index.html' if pi==1 else f'page-{pi}.html')).write_text(shell(label,body,'../',section=folder))
        else:
            chunks=[arr[i:i+40] for i in range(0,len(arr),40)] or [[]]
            for pi,chunk in enumerate(chunks,1):
                rows=''.join(row_html(p,f'{p.stem}.html',is_new=False) for p in chunk)
                pg=pager_html(pi,len(chunks))
                pinfo=(f'Página {pi} de {len(chunks)} \u00b7 ' if LANG=='es' else f'Page {pi} of {len(chunks)} \u00b7 ') if len(chunks)>1 else ''
                body=(f'<div class="page-title"><span class="eyebrow">{T("Library")}</span><h1>{label}</h1>'
                      f'<p>{pinfo}{len(arr)} '+('páginas mantenidas a partir del corpus.' if LANG=='es' else 'pages maintained from the corpus.')+'</p></div>'
                      f'{filter_bar(tagcount)}<ul class="row-list">{rows}</ul>{pg}{FILTER_JS}')
                (OUT/folder/('index.html' if pi==1 else f'page-{pi}.html')).write_text(shell(label,body,'../',section=folder))
    weekly=sorted((WIKI/'weekly').glob('*.md'),reverse=True); latest=weekly[0] if weekly else None
    entities=sorted((WIKI/'entities').glob('*.md'),key=lambda p:p.stat().st_mtime,reverse=True)
    daily=sorted((WIKI/'daily').glob('*.md'),reverse=True)
    concepts=list((WIKI/'concepts').glob('*.md'))
    corpus=[]
    for p in files:
        if p.name in ('index.md','log.md'): continue
        corpus.extend(re.findall(r'\[([^]]+)\]\((https?://[^)]+)\)',p.read_text()))
    counts=Counter(label for label,url in corpus)
    most='<section><div class="section-head"><h2>{L("Más enlazado","Most Linked")}</h2><span>{L("señales recurrentes","recurring signals")}</span></div><ol class="ranked">'+''.join(f'<li><span>{html.escape(k[:88])}</span><b>{v:02d}</b></li>' for k,v in counts.most_common(8))+'</ol></section>'
    wnum=re.search(r'W(\d+)',latest.stem).group(1) if latest and re.search(r'W(\d+)',latest.stem) else None
    wlink=f'<section><div class="section-head"><h2>{L("Síntesis semanal","Weekly synthesis")}</h2></div><p style="margin:14px 0 0"><a class="cta" href="{latest.relative_to(WIKI).with_suffix(".html").as_posix() if latest else "weekly/index.html"}">{L("Resumen de la semana","Summary for Week")} {wnum} \u2192</a></p></section>' if latest else ''
    intro=('<div class="page-title"><span class="eyebrow">AI News Wiki</span><h1>Un mapa acumulativo y enlazado de las noticias de IA.</h1><p>Cada historia tiene su propio resumen y su fuente original.</p>'+_prog()+'</div>') if LANG=='es' else '<div class="page-title"><span class="eyebrow">AI News Wiki</span><h1>A cumulative, cross-linked map of AI news.</h1><p>Every story has its own summary and original source.</p></div>'
    stats=(f'<div class="stats"><span><b>{len(files)}</b> páginas</span><span><b>{len(entities)}</b> entidades</span><span><b>{len(concepts)}</b> conceptos</span><span><b>{len(daily)}</b> resúmenes diarios</span></div>') if LANG=='es' else f'<div class="stats"><span><b>{len(files)}</b> pages</span><span><b>{len(entities)}</b> entities</span><span><b>{len(concepts)}</b> concepts</span><span><b>{len(daily)}</b> daily briefings</span></div>'
    ts=last_pass()
    if LANG=='es':
        for _i,_m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']): ts=ts.replace(f' {_m} ',f' {MONTHS_ES[_i]} ')
    note=(f'última pasada {ts}' if ts else 'última pasada') if LANG=='es' else (f'last pass {ts}' if ts else 'latest pass')
    if NEW_STORIES:
        def _nrow(x):
            sf=WIKI/'summaries'/f'{x["id"]}.md'
            lock=mark_html(x["id"])
            return f'<li class="row"><a class="row-title" href="summaries/{html.escape(x["id"],quote=True)}.html">{html.escape(x.get("title",""))}</a>{NEW_BADGE}<span class="row-meta">{html.escape(x.get("source",""))}{lock}</span></li>'
        nrows=''.join(_nrow(x) for x in NEW_STORIES)
        newsec=f'<section><div class="section-head"><h2>{L("Novedades de esta actualización","New this update")}</h2><span>{note} \u00b7 {len(NEW_STORIES)} {L("añadidas","added")}</span></div><ul class="row-list">{nrows}</ul></section>'
    elif ts:
        newsec=f'<section><div class="section-head"><h2>{L("Novedades de esta actualización","New this update")}</h2><span>{note} \u00b7 0</span></div><p class="meta">{L("Sin historias nuevas en la última pasada.","No new stories in the latest pass.")}</p></section>'
    else:
        newsec=''
    body=intro+stats+newsec+wlink+'<div class="home-grid"><div>'+section_list('Daily',daily,7)+section_list('Recently Updated' if LANG!='es' else 'Actualizado recientemente',entities[:4]+concepts[:4],8,show_kind=True,state=True)+'</div><div>'+most+'</div></div>'
    (OUT/'index.html').write_text(shell('AI News Wiki',body,'',True))
    (OUT/'assets'/'search-index.json').write_text(json.dumps(docs,ensure_ascii=False))
    (OUT/'assets'/'search.js').write_text("""const q=document.querySelector('#search'),r=document.querySelector('#results');let docs=[];fetch('assets/search-index.json').then(x=>x.json()).then(x=>docs=x);q?.addEventListener('input',()=>{let s=q.value.trim().toLowerCase();if(s.length<2){r.innerHTML='';return}let m=docs.filter(d=>(d.title+' '+d.text).toLowerCase().includes(s)).slice(0,8);r.innerHTML=m.map(d=>`<a href="${d.url}"><b>${d.title}</b><span>${d.type}${d.pend?' \\u00b7 EN':''}</span></a>`).join('')||'<i>__NORES__</i>'});""".replace('__NORES__',T('No results')))
    (OUT/'assets'/'style.css').write_text(CSS+'.a-list{list-style:none;padding:0;margin:0}.a-row{display:flex;gap:14px;padding:16px 0;border-bottom:1px solid #1c2126}.a-n{font:700 34px/1 ui-monospace,monospace;color:var(--cyan);width:30px;flex:0 0 30px}.a-t{font-size:16px;font-weight:650;line-height:1.35;display:block}.a-m{font:11px ui-monospace,monospace;color:var(--muted);margin:6px 0}.a-w{margin:0;color:#b7c0c9;font-size:14px;line-height:1.55}@media(max-width:760px){nav{gap:6px 12px!important;overflow-x:visible!important;flex-wrap:wrap!important}nav a{font-size:12px}}'+'.lang{display:flex;gap:0;margin-left:auto;border:1px solid var(--line);border-radius:6px;overflow:hidden;flex:0 0 auto}.lang a{font:700 12px ui-monospace,monospace;color:var(--muted);padding:7px 11px}.lang a.on{background:var(--cyan);color:#06222e}.langnote{border:1px solid #b8860b;color:#e0b341;padding:8px 12px;border-radius:6px;font-size:13px!important;line-height:1.5!important;margin:0 0 20px}.row-pend{font:10px ui-monospace,monospace;color:#e0b341;border:1px solid #6b5316;border-radius:4px;padding:0 5px;margin-left:8px}.daynav{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:0 0 18px}.daynav a{font:12px ui-monospace,SFMono-Regular,monospace;color:var(--cyan);border:1px solid var(--line);border-radius:6px;padding:9px 14px;max-width:48%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.daynav a:hover{border-color:var(--cyan);color:#b8e8fb}.daynav span{flex:0 0 auto}.daynav-bottom{margin:30px 0 0}.daynav a{min-height:44px;display:inline-flex;align-items:center}.src-mark{cursor:help}.row-title{flex:1 1 0}')
    (OUT/'.nojekyll').write_text('')
    sj=WIKI/'signal_data.json'
    if sj.exists():
        sd=json.loads(sj.read_text()); days=sorted(sd,reverse=True); (OUT/'signal').mkdir(exist_ok=True)
        _sf=WIKI_ES/'signal.json'; SES=json.loads(_sf.read_text()) if (LANG=='es' and _sf.exists()) else {}
        def _spage(day):
            r=sd[day]; rows=''
            for k,p in enumerate(r['picks'],1):
                _o=SES.get(day,{}).get(p['id'],{}); p=dict(p)
                override=_o.get('title')
                localized=(es_text(WIKI/'summaries'/f"{p['id']}.md")
                           if LANG=='es' and 'title' in _o and not valid_card_title(override) else None)
                p['title']=signal_display_title(override,localized,p['title'])
                p['why']=_o.get('why',p['why']); p['front']=_o.get('front',T(p['front']))
                _pn='' if LANG!='es' or _o else ' \u00b7 EN'
                rows+=f'<li class="a-row"><span class="a-n">{k}</span><div><a class="a-t" href="../summaries/{p["id"]}.html">{html.escape(p["title"])}</a><div class="a-m">{html.escape(p["front"])} \u00b7 {html.escape(p["source"])} \u00b7 {p["minutes"]} min{_pn}</div><p class="a-w">{html.escape(p["why"])}</p></div></li>'
            skipped=r['total']-r['ok']
            foot=(f'<p class="meta" style="margin-top:26px">Descartadas antes de clasificar: {skipped} de {r["total"]} historias ({r["paywall"]} con muro de pago, {r["unreadable"]} ilegibles, {r["thin"]} demasiado cortas).</p>') if LANG=='es' else f'<p class="meta" style="margin-top:26px">Skipped before ranking: {skipped} of {r["total"]} stories ({r["paywall"]} paywalled, {r["unreadable"]} unreadable, {r["thin"]} too short).</p>'
            prov=f'<p class="meta" style="border:1px solid #b8860b;color:#e0b341;padding:6px 10px;border-radius:6px;display:inline-block">{L("Provisional: el día no ha terminado. Las selecciones pueden cambiar; la versión final llega tras la revisión nocturna de fuentes.","Provisional: the day is not over. Picks may change; final version follows the overnight source check.")}</p>' if r.get('status')=='provisional' else ''
            _i=days.index(day)
            _older=days[_i+1] if _i+1<len(days) else None
            _newer=days[_i-1] if _i>0 else None
            _prev=f'<a href="{_older}.html" aria-label="Previous day">\u2190 {_older}</a>' if _older else '<span></span>'
            _next=f'<a href="{_newer}.html" aria-label="Next day">{_newer} \u2192</a>' if _newer else '<span></span>'
            daynav=f'<div class="daynav">{_prev}{_next}</div>'
            daynav_b=f'<div class="daynav daynav-bottom">{_prev}{_next}</div>'
            body=f'<div class="page-title"><span class="eyebrow">{T("Library")}</span><h1>{html.escape(T(SIGNAL_LABEL))}</h1><p>{L("Los 5 artículos que merecen tu tiempo el","The 5 articles worth your time on")} {day}{L(". Solo fuentes legibles por completo.",". Only fully readable sources.")}</p>{prov}</div>{daynav}<ol class="a-list">{rows}</ol>{foot}{daynav_b}'
            return shell(f'{SIGNAL_LABEL} {day}',body,'../',section='signal')
        for day in days: (OUT/'signal'/f'{day}.html').write_text(_spage(day))
        (OUT/'signal'/'index.html').write_text(_spage(days[0]))
    fj=WIKI/'feeds.json'
    if fj.exists():
        fr=json.loads(fj.read_text()); (OUT/'feeds').mkdir(exist_ok=True)
        tot=sum(r['stories'] for r in fr)
        trs=''.join(f'<li class="row"><span class="row-title">{html.escape(r["name"])}'+(f' <a href="{html.escape(r["url"],quote=True)}" rel="noopener">feed</a>' if r['url'] else '')+f'</span><span class="row-meta">{r["stories"]} stories'+(f' \u00b7 last {r["last"]}' if r['last'] else '')+'</span></li>' for r in fr)
        body=f'<div class="page-title"><span class="eyebrow">{T("Library")}</span><h1>{T("Feeds")}</h1><p>{L(f"{len(fr)} fuentes alimentan esta wiki; {tot} historias se han enlazado o creado a partir de ellas.",f"{len(fr)} sources feed this wiki; {tot} stories have been linked or created from them.")}</p></div><ul class="row-list">{trs}</ul>'
        (OUT/'feeds'/'index.html').write_text(shell('Feeds',body,'../',section='feeds'))
    # Hubs were removed 2026-10-01; keep old URLs alive with a redirect to Concepts.
    (OUT/'hubs').mkdir(exist_ok=True)
    _r='<!doctype html><meta charset="utf-8"><title>Moved to Concepts</title><link rel="canonical" href="../concepts/index.html"><meta http-equiv="refresh" content="0; url=../concepts/index.html"><p>Hubs were merged into <a href="../concepts/index.html">Concepts</a>.</p>'
    for _n in ['index','agentic-ai','agents-in-practice','business-of-ai','frontier-models','safety-governance']:
        (OUT/'hubs'/f'{_n}.html').write_text(_r)
    print(f'Built {len(files)} wiki pages in docs/')

CSS='''
:root{--bg:#0b0d0f;--panel:#111418;--line:#242a30;--text:#e8edf2;--muted:#8c98a4;--cyan:#74c7e8;--green:#8ad6b1;--max:1120px}*{box-sizing:border-box}html{background:var(--bg);color:var(--text);font-family:Inter,ui-sans-serif,system-ui,-apple-system,sans-serif}body{margin:0}a{color:var(--cyan);text-decoration:none}a:hover{color:#b8e8fb}header{height:58px;border-bottom:1px solid var(--line);display:flex;align-items:center;padding:0 28px;gap:30px;position:sticky;top:0;background:rgba(11,13,15,.94);backdrop-filter:blur(12px);z-index:10}.brand{font-weight:750;color:var(--text);font-size:17px;letter-spacing:-.02em}.brand span{color:var(--cyan)}nav{display:flex;gap:22px;flex:1}nav a,.search-link{font-size:13px;color:var(--muted)}nav a:hover{color:var(--text)}nav a.active{color:var(--text);font-weight:700;border-bottom:2px solid var(--cyan);padding-bottom:2px}main{max-width:var(--max);margin:0 auto;padding:52px 28px 90px}.stats{font:12px ui-monospace,SFMono-Regular,monospace;color:var(--muted);display:flex;gap:20px;margin-bottom:22px}.stats b{color:var(--text)}.eyebrow{text-transform:uppercase;letter-spacing:.13em;color:var(--green);font-size:11px;font-weight:700}.cta{display:inline-block;margin-top:18px;color:var(--cyan);font-weight:650}.home-grid{display:grid;grid-template-columns:1fr 1fr;gap:46px}section{margin:0 0 42px}.section-head{display:flex;align-items:baseline;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:10px}.section-head h2{font-size:12px;text-transform:uppercase;letter-spacing:.12em;margin:0;color:#c3cbd3}.section-head span{font-size:11px;color:var(--muted)}.ranked{list-style:none;padding:0;margin:0}.ranked li{border-bottom:1px solid #1c2126;padding:11px 0;display:flex;justify-content:space-between;gap:18px}.ranked li span{color:#b8c2cb;font-size:13px}.ranked b{font:12px ui-monospace,monospace;color:var(--muted)}.filter-bar{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 20px}.chip{font:12px ui-monospace,SFMono-Regular,monospace;background:transparent;border:1px solid var(--line);color:var(--muted);border-radius:999px;padding:5px 12px;cursor:pointer}.chip span{color:var(--cyan);margin-left:7px}.chip:hover{border-color:#3b4b56;color:var(--text)}.chip.active{background:var(--cyan);border-color:var(--cyan);color:#06222e}.chip.active span{color:#06222e}.chip-more{display:inline-block}.filter-bar:not(.expanded) .chip-extra{display:none}.row-list{list-style:none;padding:0;margin:0 0 42px}.row{display:flex;align-items:flex-start;gap:14px;border-bottom:1px solid #1c2126;padding:9px 0}.row-title{font-size:14px;flex:1 1 0;min-width:180px}.row-kind{flex:0 0 90px;font:11px ui-monospace,monospace;color:var(--green);text-transform:uppercase;letter-spacing:.06px;padding-top:2px}.row-tags{display:flex;gap:6px;flex-wrap:wrap;flex:2 1 0}.row-tags code{background:#171b20;border:1px solid var(--line);padding:1px 5px;border-radius:4px;font-size:11px;color:var(--cyan);white-space:nowrap}.new-badge{display:inline-block;font:10px ui-monospace,SFMono-Regular,monospace;text-transform:uppercase;letter-spacing:.08em;color:var(--green);border:1px solid #2c4a3b;border-radius:999px;padding:1px 7px;margin-left:8px;vertical-align:middle;white-space:nowrap}.row-meta{flex:0 0 auto;font:11px ui-monospace,SFMono-Regular,monospace;color:var(--muted);white-space:nowrap;padding-top:2px}.pager{display:flex;gap:10px;margin:20px 0 8px;font:12px ui-monospace,monospace}.pager a{color:var(--cyan);border:1px solid var(--line);border-radius:4px;padding:3px 10px}.pager b{color:var(--text);border:1px solid var(--cyan);border-radius:4px;padding:3px 10px}.search-wrap{position:relative;width:250px}.search-wrap input{width:100%;background:#111418;border:1px solid var(--line);color:var(--text);border-radius:6px;padding:9px 12px;outline:none}.search-wrap input:focus{border-color:#426c80}#results{position:absolute;right:0;top:42px;width:420px;background:#111418;border:1px solid var(--line);border-radius:8px;box-shadow:0 16px 50px #000;padding:5px;max-height:420px;overflow:auto}#results:empty{display:none}#results a{display:flex;justify-content:space-between;padding:10px;border-radius:5px;color:var(--text)}#results a:hover{background:#182027}#results span{color:var(--muted);font-size:11px}article{max-width:800px;margin:auto}article h1{font-size:clamp(25px,3.2vw,32px);letter-spacing:-.025em;line-height:1.16;margin:12px 0 26px}article h2{margin-top:46px;border-bottom:1px solid var(--line);padding-bottom:10px;font-size:21px}article h3{margin-top:32px;font-size:16px}article p,article li{color:#b7c0c9;line-height:1.7;font-size:15px}article li{margin:8px 0}article>p.meta+ p code{display:inline-block;margin:3px 4px 3px 0;color:var(--cyan)}article code{background:#171b20;border:1px solid var(--line);padding:2px 5px;border-radius:4px;font-size:12px}.meta{color:var(--muted);font:12px ui-monospace,monospace}.page-title{margin-bottom:28px}.page-title h1{font-size:clamp(28px,3.6vw,36px);margin:10px 0}.page-title p{color:var(--muted)}footer{border-top:1px solid var(--line);padding:24px;text-align:center;color:#5f6972;font-size:12px}@media(max-width:760px){article p,article li{font-size:16px;line-height:1.72}article h2{margin-top:38px}.page-title h1{font-size:28px}header{padding:10px 16px;gap:8px 16px;flex-wrap:wrap;height:auto}nav{display:flex;order:3;flex:1 1 100%;overflow-x:auto;gap:18px;padding-bottom:4px;scrollbar-width:none}nav::-webkit-scrollbar{display:none}nav a{white-space:nowrap}.search-wrap{width:auto;flex:1}.home-grid{grid-template-columns:1fr}main{padding:34px 18px 70px}.stats{overflow:auto}article h1{font-size:25px}#results{width:100%}.row{flex-wrap:wrap;gap:6px 12px;padding:10px 0}.row-title{flex:1 1 100%;min-width:0}.row-kind{flex:0 0 auto;padding-top:0}.row-tags{flex:1 1 auto}.row-meta{margin-left:auto;padding-top:0}}@media(max-width:860px){.row{flex-wrap:wrap;gap:6px 12px;align-items:flex-start}.row-title{flex:1 1 100%;min-width:0}.row-kind{flex:0 0 auto;padding-top:0}.row-tags{flex:1 1 auto}.row-meta{margin-left:auto;padding-top:0}}.tree details{margin:0 0 2px}.tree summary{cursor:pointer;list-style:none;font:700 15px/1.9 ui-monospace,monospace;color:#e8edf3;user-select:none}.tree summary::before{content:"+";display:inline-block;width:16px;color:#6b7684}.tree details[open]>summary::before{content:"-"}.tree .tc{margin-left:10px;font:400 11px ui-monospace,monospace;color:#6b7684}.tree .tm{margin-left:16px}.tree .td{margin-left:32px}.tree .td summary{font:400 12px/2 ui-monospace,monospace;color:#9aa5b1}.tree .tree-list{margin-left:48px;margin-bottom:10px}
'''
if __name__=='__main__': main()
