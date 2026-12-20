#!/usr/bin/env python3
"""Regression guard (post-build): every Signal day page, in EN and ES, must end with
previous/next day buttons and must NOT carry the long 'Other days' date archive.
Run after build_site.py; exits non-zero on any failure."""
import html,json,re,sys,pathlib
from i18n import markdown_h1, signal_display_title, valid_card_title
ROOT=pathlib.Path(__file__).resolve().parent.parent/'docs'
fails=[];checked=0; cards_checked=0
stamp='<!-- en-sha: 97d9953320 -->\n# Título real\n'
for case,got,want in (
    ('heading after translation stamp',markdown_h1(stamp),'Título real'),
    ('malformed override fallback',signal_display_title('-- en-sha: 97d9953320 -->',stamp,'English title'),'Título real'),
    ('missing localized page fallback',signal_display_title('',None,'English title'),'English title'),
    ('keep valid editorial override',signal_display_title('Título editorial',stamp,'English title'),'Título editorial'),
):
    if got!=want: fails.append(f'{case}: {got!r} != {want!r}')
source=ROOT.parent/'wiki_es'/'signal.json'
for day,picks in json.loads(source.read_text()).items():
    for story,pick in picks.items():
        if not valid_card_title(pick.get('title')): fails.append(f'es/{day}: invalid title for {story}')
for lang,base in (('en',ROOT/'signal'),('es',ROOT/'es'/'signal')):
    days=sorted((p.stem for p in base.glob('*.html') if re.fullmatch(r'\d{4}-\d\d-\d\d',p.stem)),reverse=True)
    if not days: fails.append(f'{lang}: no signal day pages'); continue
    for pg in [base/f'{d}.html' for d in days]+[base/'index.html']:
        h=pg.read_text(); checked+=1
        name=f'{lang}/{pg.name}'
        day=days[0] if pg.name=='index.html' else pg.stem
        cards=re.findall(r'<a class="a-t" href="[^"]+">(.*?)</a>',h,re.S)
        cards_checked+=len(cards)
        if not cards or len(cards)!=h.count('class="a-row"'):
            fails.append(f'{name}: incomplete Signal card titles')
        for title in cards:
            if not valid_card_title(html.unescape(title)):
                fails.append(f'{name}: invalid rendered Signal title')
        if re.search(r'Other days|Otros d\u00edas',h): fails.append(f'{name}: date archive list present')
        links=re.findall(r'href="(\d{4}-\d\d-\d\d)\.html"',h)
        navs=re.findall(r'<div class="daynav[^"]*">(.*?)</div>',h,re.S)
        i=days.index(day); older=days[i+1] if i+1<len(days) else None; newer=days[i-1] if i>0 else None
        want=sorted(x for x in (older,newer) if x)
        if len(navs)!=2: fails.append(f'{name}: expected top and bottom daynav, found {len(navs)}'); continue
        for k,n in enumerate(navs):
            got=sorted(re.findall(r'href="(\d{4}-\d\d-\d\d)\.html"',n))
            if got!=want: fails.append(f'{name}: daynav {k} links {got} != {want}')
        if len(links)!=2*len(want): fails.append(f'{name}: {len(links)} date links on page, expected {2*len(want)}')
        if h.rfind('class="daynav daynav-bottom"')<h.rfind('</ol>'): fails.append(f'{name}: bottom nav is not after the picks')
        for x in want:
            if not (base/f'{x}.html').exists(): fails.append(f'{name}: link to missing {x}')
if fails:
    print('SIGNAL NAV FAIL'); [print(' ',f) for f in fails[:30]]; sys.exit(1)
print(f'signal nav and titles ok: {checked} pages, {cards_checked} cards')
