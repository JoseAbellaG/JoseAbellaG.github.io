"""Check generated pages, local links, fragment targets and preserved archive text."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.links=[];self.ids=set();self.h1=0;self.text=[];self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='h1':self.h1+=1
        if a.get('id'):self.ids.add(a['id'])
        if a.get('name'):self.ids.add(a['name'])
        for key in ['href','src']:
            if a.get(key):self.links.append(a[key])
    def handle_data(self,data):self.text.append(data)

files=[p for p in ROOT.rglob('*.html') if 'content' not in p.parts]
parsed={p.resolve():Page(p.read_text(encoding='utf-8')) for p in files}
errors=[]
for path,page in parsed.items():
    if page.h1!=1:errors.append(f'{path.name}: expected one h1, got {page.h1}')
    for link in page.links:
        u=urlsplit(link)
        if u.scheme or u.netloc:continue
        target=(ROOT/unquote(u.path.lstrip('/'))) if u.path.startswith('/') else (path.parent/unquote(u.path)) if u.path else path
        if target.is_dir():target=target/'index.html'
        target=target.resolve()
        if not target.exists():errors.append(f'{path.relative_to(ROOT)}: missing {link}')
        elif u.fragment and target in parsed and unquote(u.fragment) not in parsed[target].ids:errors.append(f'{path.relative_to(ROOT)}: missing anchor {link}')

archive=json.loads((ROOT/'content/archive.json').read_text(encoding='utf-8'))
assert len([x for x in archive if x['tipo']=='post'])==35
assert len([x for x in archive if x['tipo']=='page'])==7
for x in archive:
    folder='articulos' if x['tipo']=='post' else 'conceptos'
    target=ROOT/'paleociencia'/folder/(x['slug']+'.html')
    original=re.sub(r'<div>\s*(?:Play|Pause)\s*</div>','',x['html'])
    text=''.join(Page(original).text)
    normalize=lambda s:re.sub(r'\s+','',s)
    if normalize(text) not in normalize(''.join(parsed[target.resolve()].text)):errors.append('Archive text changed: '+x['slug'])
if errors:
    print('\n'.join(errors));raise SystemExit(1)
print(f'OK: {len(files)} HTML pages, local links, fragments and all 42 archive texts.')
