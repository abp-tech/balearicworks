"""Check production metadata against the actual routes and article content."""
import html
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'_site'
titles=set();descriptions=set();count=0
for page in OUTPUT.rglob('*.html'):
    markup=page.read_text()
    graph=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',markup,re.S)[1])['@graph']
    ids=[n['@id'] for n in graph]
    assert len(ids)==len(set(ids)), f'Duplicate schema IDs: {page}'
    by_type={n['@type']:n for n in graph}
    canonical=re.search(r'<link rel="canonical" href="([^"]+)"',markup)[1]
    path=urlsplit(canonical).path
    title=html.unescape(re.search(r'<title>(.*?)</title>',markup)[1])
    description=html.unescape(re.search(r'<meta name="description" content="([^"]*)"',markup)[1])
    assert title.count('Balearic Works')==1, f'Repeated or missing brand: {page}'
    if 'content="index,follow"' in markup:
        assert title not in titles and description not in descriptions, f'Duplicate metadata: {page}'
        titles.add(title);descriptions.add(description)
    assert by_type['WebSite']['url']=='https://balearicworks.es/'
    if path.startswith('/servicios/') and path!='/servicios/':
        service=by_type['Service']
        assert service['provider']['@id']=='https://balearicworks.es/#empresa'
        assert service['areaServed']['name']=='Mallorca'
    if path.startswith('/articulos/') and path!='/articulos/':
        article=json.loads((ROOT/'content/articles'/(path.strip('/').split('/')[-1]+'.json')).read_text())
        schema=by_type['Article']
        assert schema['headline']==article['title']
        assert html.unescape(re.search(r'<h1>(.*?)</h1>',markup)[1])==article['title']
        assert schema['datePublished']==article['datePublished']
        assert schema['dateModified']==article['dateModified']
    if 'BreadcrumbList' in by_type:
        trail=by_type['BreadcrumbList']['itemListElement']
        assert len(trail)>=2 and trail[0]['name']=='Inicio'
        assert trail[-1]['item']==canonical
    image=re.search(r'<meta property="og:image" content="([^"]+)"',markup)[1]
    assert (OUTPUT/urlsplit(image).path.lstrip('/')).exists(), f'Missing share image: {page}'
    assert 'og:site_name' in markup and 'twitter:card' in markup
    count+=1
print(f'OK: metadata, canonicals, share images and structured data for {count} pages.')
