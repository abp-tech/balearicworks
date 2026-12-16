"""Check generated preview links, anchors, assets and isolation from production."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1] / 'preview'

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(); self.path=path; self.ids=[]; self.refs=[]; self.h1=0; self.main=0; self.noindex=False
        self.feed(path.read_text())
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        self.h1 += tag=='h1'; self.main += tag=='main'
        if tag=='meta' and a.get('name')=='robots': self.noindex='noindex' in a.get('content','')
        for attr in ['href','src']:
            if a.get(attr): self.refs.append(a[attr])
        if a.get('srcset'): self.refs.extend(v.strip().split()[0] for v in a['srcset'].split(','))

pages={p.resolve():Page(p) for p in ROOT.rglob('*.html')}
errors=[]; count=0
for path,page in pages.items():
    if not page.noindex: errors.append(str(path)+': missing noindex')
    if path.name!='revision.html' and (page.h1!=1 or page.main!=1): errors.append(str(path)+': headings/landmark')
    if len(page.ids)!=len(set(page.ids)): errors.append(str(path)+': duplicate IDs')
    for ref in page.refs:
        u=urlsplit(ref)
        if u.scheme or u.netloc: continue
        dest=(path.parent/unquote(u.path)).resolve() if u.path else path
        if dest.is_dir(): dest=dest/'index.html'
        count+=1
        if not dest.exists(): errors.append(f'{path.relative_to(ROOT)}: missing {ref}')
        elif u.fragment and dest in pages and unquote(u.fragment) not in pages[dest].ids: errors.append(f'{path.relative_to(ROOT)}: missing anchor {ref}')
assert not (ROOT/'CNAME').exists(), 'Preview must not contain a deployment domain'
if errors: raise SystemExit('\n'.join(errors))
print(f'OK: {len(pages)} HTML pages, {count} local references; noindex and no deployment domain.')
