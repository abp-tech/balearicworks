#!/usr/bin/env python3
"""Genera HTML editorial estático. Sin dependencias ni JavaScript de lectura."""
import argparse
import html
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://balearicworks.es'
SERVICES = {
    'reformas': ('Reformas integrales en Mallorca', '/#reformas-integrales'),
    'locales': ('Adecuación de locales y oficinas en Mallorca', '/#locales-oficinas'),
    'mantenimiento': ('Mantenimiento de propiedades en Mallorca', '/#mantenimiento-propiedades'),
}
E = lambda s: html.escape(str(s), quote=True)


def safe_url(value):
    parsed = urlparse(value)
    if not ((parsed.scheme == 'https' and parsed.netloc) or (value.startswith('/') and not value.startswith('//'))):
        raise ValueError(f'URL no permitida: {value}')
    return E(value)


def load_articles():
    articles = []
    for path in sorted((ROOT / 'content/articles').glob('*.json')):
        a = json.loads(path.read_text())
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', a['slug']):
            raise ValueError(f'Slug no válido: {path.name}')
        if a['status'] not in ('draft', 'published') or a['service'] not in SERVICES:
            raise ValueError(f'Estado o servicio no válido: {path.name}')
        if not a['sections'] or not a['title'] or not a['description']:
            raise ValueError(f'Artículo incompleto: {path.name}')
        ids = [s['id'] for s in a['sections']]
        if len(set(ids)) != len(ids) or any(not re.fullmatch(r'[a-z0-9-]+', i) for i in ids):
            raise ValueError(f'Anclas duplicadas o no válidas: {path.name}')
        for source in a['sources']:
            safe_url(source['url'])
        safe_url(a['author']['url'])
        for picture in [a.get('image'), *a.get('gallery', [])]:
            if not picture:
                continue
            for variant in picture['variants']:
                asset = (ROOT / variant['src'].lstrip('/')).resolve()
                if not asset.is_relative_to((ROOT / 'assets/articulos').resolve()) or not asset.is_file():
                    raise ValueError(f'Imagen editorial no disponible: {path.name}')
            if not picture['alt'] or not picture.get('source'):
                raise ValueError(f'Falta descripción o procedencia de imagen: {path.name}')
        if a['status'] == 'published':
            if not a.get('reviewed') or not a['author']['name']:
                raise ValueError(f'Falta revisión o autoría: {path.name}')
            published = datetime.fromisoformat(a['datePublished'])
            modified = datetime.fromisoformat(a['dateModified'])
            if modified < published or published.date() > datetime.now().date() or modified.date() > datetime.now().date():
                raise ValueError(f'Fechas de publicación no válidas: {path.name}')
        words = sum(len(p.split()) for s in a['sections'] for p in s['paragraphs'])
        a['readingMinutes'] = max(1, round(words / 200))
        articles.append(a)
    if len({a['slug'] for a in articles}) != len(articles):
        raise ValueError('Slugs duplicados')
    return sorted(articles, key=lambda a: a['datePublished'] or '', reverse=True)


def href(a):
    return '/articulos/' + a['slug'] + '/'


def event(a, name):
    return f'data-evento="{name}" data-ubicacion="articulo" data-articulo="{E(a["slug"])}"'


def header():
    return '''<header class="cabecera"><div class="contenedor cabecera__fila">
<a class="marca" href="/" aria-label="Balearic Works, inicio"><img src="/assets/logo.svg" alt="Balearic Works" width="233" height="43"></a>
<div class="cabecera__actividad"><p class="micro">Reformas y mantenimiento</p><p class="cabecera__lugar">Mallorca, Illes Balears</p></div>
<nav class="nav" aria-label="Principal"><a class="nav__enlace" href="/#servicios">Servicios</a><a class="nav__enlace" href="/articulos/" aria-current="true">Artículos</a><a class="nav__enlace" href="/#contacto">Contacto</a><a class="boton" href="/#contacto">Pedir presupuesto</a></nav>
''' + mobile_nav() + '</div></header>'


def mobile_nav():
    return '''<details class="nav-movil"><summary>Menú</summary><nav aria-label="Principal móvil"><a href="/">Inicio</a><a href="/#servicios">Servicios</a><a href="/articulos/">Artículos</a><a href="/#contacto">Contacto</a></nav></details>'''


def footer():
    source = (ROOT / 'index.html').read_text()
    fragment = re.search(r'<footer class="cierre">.*?</footer>', source, re.S).group()
    fragment = re.sub(r'(src|href)="(assets/|aviso-legal|privacidad|cookies)', r'\1="/\2', fragment)
    fragment = fragment.replace('href="#', 'href="/#')
    return fragment


def date_label(a):
    if a['status'] == 'draft':
        return 'Borrador editorial · Pendiente de revisión'
    dt = datetime.fromisoformat(a['datePublished'])
    return f'<time datetime="{E(a["datePublished"])}">{dt:%d/%m/%Y}</time>'


def picture(p, role='card'):
    if not p:
        return ''
    variants = p['variants']
    original = max(variants, key=lambda v: v['width'])
    srcset = ', '.join(f'{safe_url(v["src"])} {v["width"]}w' for v in variants)
    sizes = '(max-width: 599px) calc(100vw - 48px), (max-width: 959px) calc((100vw - 108px) / 2), 632px' if role == 'card' else '(max-width: 959px) calc(100vw - 48px), 1088px'
    if role == 'body':
        sizes = '(max-width: 599px) calc(100vw - 48px), (max-width: 959px) calc((100vw - 104px) / 2), 360px'
    loading = 'fetchpriority="high" loading="eager"' if role == 'cover' else 'loading="lazy"'
    caption = f'<figcaption>{E(p["caption"])}</figcaption>' if p.get('caption') and role != 'card' else ''
    label = f'<p class="micro">{E(p["label"])}</p>' if p.get('label') else ''
    return f'''<figure class="editorial-imagen editorial-imagen--{role} editorial-imagen--{E(p.get('kind', 'photo'))}">{label}<img src="{safe_url(original['src'])}" srcset="{srcset}" sizes="{sizes}" width="{original['width']}" height="{original['height']}" alt="{E(p['alt'])}" {loading} decoding="async">{caption}</figure>'''


def card(a):
    return f'''<article class="articulo-tarjeta">{picture(a.get('image'))}<p class="micro">{E(a['category'])}</p>
<h2><a href="{href(a)}">{E(a['title'])}</a></h2><p>{E(a['summary'])}</p>
<p class="articulo-meta">{date_label(a)} · {a['readingMinutes']} min de lectura</p></article>'''


def breadcrumbs(a=None):
    trail = '<li><a href="/">Inicio</a></li>'
    trail += '<li><a href="/articulos/">Artículos</a></li>' if a else '<li aria-current="page">Artículos</li>'
    if a:
        trail += '<li aria-current="page">' + E(a['title']) + '</li>'
    return '<nav class="migas" aria-label="Ruta de navegación"><ol>' + trail + '</ol></nav>'


def page(title, description, path, body, preview, schemas, indexable=True, image=None):
    url = ORIGIN + path
    noindex = preview or not indexable
    markup = json.dumps({'@context': 'https://schema.org', '@graph': schemas}, ensure_ascii=False).replace('<', '\\u003c')
    social_image = ''
    if image:
        cover = max(image['variants'], key=lambda v: v['width'])
        social_image = f'<meta property="og:image" content="{E(ORIGIN + cover["src"])}"><meta property="og:image:alt" content="{E(image["alt"])}"><meta property="og:image:width" content="{cover["width"]}"><meta property="og:image:height" content="{cover["height"]}">'
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} · Balearic Works</title><meta name="description" content="{E(description)}"><meta name="theme-color" content="#28306e">
{'<meta name="robots" content="noindex, follow">' if noindex else ''}
<link rel="canonical" href="{E(url)}"><meta property="og:type" content="{'article' if path != '/articulos/' else 'website'}"><meta property="og:locale" content="es_ES"><meta property="og:site_name" content="Balearic Works"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{E(url)}">
{social_image}
<link rel="icon" href="/assets/logo-marca.svg" type="image/svg+xml"><link rel="preload" href="/assets/fonts/figtree-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/css/styles.css"><link rel="stylesheet" href="/css/articulos.css">
<script type="application/ld+json">{markup}</script></head><body class="editorial"><a class="skip" href="#contenido">Ir al contenido</a>{header()}
{'<p class="editorial-aviso">Vista editorial: los borradores no están publicados ni se incluyen en el sitemap.</p>' if preview else ''}
<main id="contenido">{body}</main>{footer()}<script src="/js/consentimiento.js" defer></script></body></html>'''


def breadcrumb_schema(a=None):
    items = [('Inicio', ORIGIN + '/'), ('Artículos', ORIGIN + '/articulos/')]
    if a:
        items.append((a['title'], ORIGIN + href(a)))
    return {'@type': 'BreadcrumbList', 'itemListElement': [dict({'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': url}) for i, (name, url) in enumerate(items)]}


def index_page(articles, preview):
    cards = ''.join(card(a) for a in articles)
    body = f'''<div class="contenedor">{breadcrumbs()}<section class="editorial-intro"><p class="micro">Criterio y ejecución / Mallorca</p><h1 class="hero">Artículos sobre reformas<br class="solo-escritorio"> y mantenimiento.</h1><p class="intro">Ideas y criterios para preparar una reforma, cuidar tu propiedad y entender cómo se ejecutan los trabajos.</p></section>
<section class="editorial-listado" aria-labelledby="articulos-titulo"><div class="editorial-apertura"><h2 id="articulos-titulo">Últimos artículos</h2><p>Reformas · Mantenimiento · Ejecución de obra</p></div><div class="articulos-rejilla">{cards if cards else '<p>Estamos preparando las primeras guías. Mientras tanto, puedes consultar nuestros servicios o contarnos qué necesita tu inmueble.</p>'}</div></section>
<aside class="editorial-cta"><h2>¿Qué necesita tu inmueble?</h2><p>Cuéntanos qué quieres reformar o mantener y dónde está la propiedad.</p><div class="acciones"><a class="boton" href="/#contacto">Contactar con el equipo</a><a href="/#servicios">Ver servicios en Mallorca</a></div></aside></div>'''
    schema = [breadcrumb_schema(), {'@type': 'CollectionPage', 'name': 'Artículos sobre reformas y mantenimiento', 'url': ORIGIN + '/articulos/', 'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': ORIGIN + href(a), 'name': a['title']} for i, a in enumerate(articles)]}}]
    return page('Artículos sobre reformas y mantenimiento en Mallorca', 'Guías para preparar reformas y mantenimiento en Mallorca. Ejecución de obra, coordinación y cuidado de propiedades con Balearic Works.', '/articulos/', body, preview, schema, bool(articles))


def detail_page(a, others, preview):
    service_title, service_href = SERVICES[a['service']]
    toc = ''.join(f'<li><a href="#{s["id"]}">{E(s["title"])}</a></li>' for s in a['sections'])
    sections = []
    for s in a['sections']:
        content = ''.join('<p>' + E(p) + '</p>' for p in s['paragraphs'])
        if s.get('showServiceLink'):
            content += f'<p>Consulta el alcance del servicio: <a {event(a, "articulo_servicio")} href="{service_href}">{E(service_title)}</a>.</p>'
        sections.append(f'<section id="{s["id"]}"><h2>{E(s["title"])}</h2>{content}</section>')
        if s['id'] == a.get('galleryAfter') and a.get('gallery'):
            sections.append('<div class="editorial-galeria" role="group" aria-label="Imágenes de la publicación de locales y oficinas">' + ''.join(picture(p, 'body') for p in a['gallery']) + '</div>')
    sources = ''.join(f'<li><a href="{safe_url(s["url"])}">{E(s["label"])}</a></li>' for s in a['sources'])
    updated = ''
    if a['dateModified'] and a['dateModified'] != a['datePublished']:
        updated = f' · Actualizado <time datetime="{E(a["dateModified"])}">{datetime.fromisoformat(a["dateModified"]):%d/%m/%Y}</time>'
    related = [o for o in others if o['slug'] != a['slug']][:2]
    related_html = '<section class="editorial-relacionados"><h2>Seguir leyendo</h2><div class="articulos-rejilla">' + ''.join(card(o) for o in related) + '</div></section>' if related else ''
    body = f'''<div class="contenedor">{breadcrumbs(a)}<article><header class="editorial-intro editorial-intro--detalle"><p class="micro">{E(a['category'])} / Mallorca</p><h1 class="hero">{E(a['title'])}</h1><p class="intro">{E(a['summary'])}</p><p class="articulo-meta">Por <a href="{safe_url(a['author']['url'])}">{E(a['author']['name'])}</a> · {date_label(a)}{updated} · {a['readingMinutes']} min de lectura</p></header>
{picture(a.get('image'), 'cover')}
<div class="lectura"><nav class="lectura-indice" aria-label="En este artículo"><p class="micro">En este artículo</p><ol>{toc}</ol><a class="lectura-servicio" {event(a, 'articulo_servicio')} href="{service_href}">{E(service_title)}</a></nav><div class="lectura-cuerpo">{''.join(sections)}
{'<aside class="lectura-fuentes"><h2>Publicación de origen</h2><ul>' + sources + '</ul></aside>' if sources else ''}
<aside class="editorial-cta"><p class="micro">De la lectura a tu inmueble</p><h2>Hablemos de tu próximo trabajo.</h2><p>Comparte la ubicación y la documentación disponible para valorar el siguiente paso.</p><div class="acciones"><a class="boton" {event(a, 'articulo_contacto')} href="/#contacto">Consultar mi proyecto</a><a {event(a, 'articulo_servicio')} href="{service_href}">{E(service_title)}</a></div></aside>
<p class="lectura-volver"><a href="/articulos/">Volver a todos los artículos</a> · <a href="/">Inicio de Balearic Works</a></p></div></div></article>{related_html}</div>'''
    schema = [breadcrumb_schema(a)]
    if a['status'] == 'published':
        schema.append({'@type': 'BlogPosting', '@id': ORIGIN + href(a) + '#article', 'mainEntityOfPage': ORIGIN + href(a), 'headline': a['title'], 'description': a['description'], 'inLanguage': 'es', 'articleSection': a['category'], 'datePublished': a['datePublished'], 'dateModified': a['dateModified'], 'author': {'@type': 'Organization', **a['author']}, 'publisher': {'@type': 'Organization', 'name': 'Balearic Works', 'url': ORIGIN + '/'}, 'citation': [s['url'] for s in a['sources']]})
        if a.get('image'):
            schema[-1]['image'] = ORIGIN + max(a['image']['variants'], key=lambda v: v['width'])['src']
    return page(a['title'], a['description'], href(a), body, preview, schema, image=a.get('image'))


def build(preview=False):
    all_articles = load_articles()
    published = [a for a in all_articles if a['status'] == 'published']
    selected = all_articles if preview else published
    target = ROOT / 'preview' if preview else ROOT
    if preview:
        if target.exists():
            shutil.rmtree(target)
        target.mkdir()
        for name in ['assets', 'css', 'js']:
            shutil.copytree(ROOT / name, target / name)
        for path in ROOT.glob('*.html'):
            shutil.copy2(path, target / path.name)
    directory = target / 'articulos'
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir()
    (directory / 'index.html').write_text(index_page(selected, preview))
    for a in selected:
        dest = directory / a['slug']
        dest.mkdir()
        (dest / 'index.html').write_text(detail_page(a, selected, preview))
    if preview:
        (target / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    else:
        ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
        ET.register_namespace('', ns)
        sitemap = ET.parse(ROOT / 'sitemap.xml')
        root = sitemap.getroot()
        for node in list(root):
            loc = node.find(f'{{{ns}}}loc')
            if loc is not None and loc.text.startswith(ORIGIN + '/articulos/'):
                root.remove(node)
        if published:
            for url, date in [(ORIGIN + '/articulos/', max(a['dateModified'] for a in published))] + [(ORIGIN + href(a), a['dateModified']) for a in published]:
                node = ET.SubElement(root, f'{{{ns}}}url')
                ET.SubElement(node, f'{{{ns}}}loc').text = url
                ET.SubElement(node, f'{{{ns}}}lastmod').text = date
        ET.indent(sitemap, space='  ')
        sitemap.write(ROOT / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    return {'mode': 'preview' if preview else 'production', 'articles': len(selected), 'draftsExcluded': 0 if preview else len(all_articles) - len(published), 'output': str(directory)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    print(json.dumps(build(args.preview), ensure_ascii=False))
