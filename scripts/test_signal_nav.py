#!/usr/bin/env python3
"""Regression guard (post-build): every Signal day page, in EN and ES, must end with
previous/next day buttons and must NOT carry the long 'Other days' date archive.
Run after build_site.py; exits non-zero on any failure."""
import re,sys,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent/'docs'
fails=[];checked=0
for lang,base in (('en',ROOT/'signal'),('es',ROOT/'es'/'signal')):
    days=sorted((p.stem for p in base.glob('*.html') if re.fullmatch(r'\d{4}-\d\d-\d\d',p.stem)),reverse=True)
    if not days: fails.append(f'{lang}: no signal day pages'); continue
    for pg in [base/f'{d}.html' for d in days]+[base/'index.html']:
        h=pg.read_text(); checked+=1
        name=f'{lang}/{pg.name}'
        day=days[0] if pg.name=='index.html' else pg.stem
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
print(f'signal nav ok: {checked} pages')
