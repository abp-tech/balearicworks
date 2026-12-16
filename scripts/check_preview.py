"""Check generated preview links, anchors, assets and isolation from production."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import argparse
import xml.etree.ElementTree as ET

parser=argparse.ArgumentParser()
parser.add_argument('--production',action='store_true')
args=parser.parse_args()
ROOT = Path(__file__).resolve().parents[1] / ('_site' if args.production else 'preview')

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
    auxiliary=path.name=='404.html' or path.parent.name in ['solicitud-enviada','error-envio']
    if page.noindex != (not args.production or auxiliary): errors.append(str(path)+': incorrect indexing')
    if path.name!='revision.html' and (page.h1!=1 or page.main!=1): errors.append(str(path)+': headings/landmark')
    if len(page.ids)!=len(set(page.ids)): errors.append(str(path)+': duplicate IDs')
    for ref in page.refs:
        u=urlsplit(ref)
        if u.scheme or u.netloc: continue
        dest=((ROOT/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (path.parent/unquote(u.path))).resolve() if u.path else path
        if dest.is_dir(): dest=dest/'index.html'
        count+=1
        if not dest.exists(): errors.append(f'{path.relative_to(ROOT)}: missing {ref}')
        elif u.fragment and dest in pages and unquote(u.fragment) not in pages[dest].ids: errors.append(f'{path.relative_to(ROOT)}: missing anchor {ref}')
if args.production:
    assert (ROOT/'CNAME').read_text().strip()=='balearicworks.es'
    assert not (ROOT/'revision.html').exists()
    assert 'Disallow: /' not in (ROOT/'robots.txt').read_text()
    sitemap=ET.parse(ROOT/'sitemap.xml')
    for loc in sitemap.findall('.//{*}loc'):
        url=urlsplit(loc.text)
        dest=ROOT/url.path.lstrip('/')
        if dest.is_dir():dest=dest/'index.html'
        assert dest.resolve() in pages and not pages[dest.resolve()].noindex
    contact=(ROOT/'contacto/index.html').read_text()
    assert 'action="https://api.web3forms.com/submit"' in contact
    assert 'data-preview="false"' in contact
    assert 'name="access_key"' in contact
    for page in pages:
        assert 'Borrador editorial' not in page.read_text()
        assert 'Previsualización:' not in page.read_text()
else:
    assert not (ROOT/'CNAME').exists(), 'Preview must not contain a deployment domain'
if errors: raise SystemExit('\n'.join(errors))
print(f'OK: {len(pages)} HTML pages, {count} local references; '+('production indexing, sitemap and form configured.' if args.production else 'noindex and no deployment domain.'))
