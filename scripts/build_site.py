#!/usr/bin/env python3
"""Build the reviewed, static multipage site. Default output is a safe preview.

No framework, runtime template engine, analytics or remote fonts are required.
Build output is isolated; production files are copied to the Pages root only for an authorized release.
"""
import argparse
import html
import json
import re
import shutil
from pathlib import Path
from site_metadata import page_metadata

ROOT = Path(__file__).resolve().parents[1]
DESIGN_FILE = ROOT / 'src' / 'design.json'
DESIGN = json.loads((DESIGN_FILE if DESIGN_FILE.exists() else ROOT / 'src/figma-content.json').read_text())
IMAGES = json.loads((ROOT / 'src/images.json').read_text())
USED = {}
SEO = json.loads((ROOT/'src/seo.json').read_text())
ARTICLES = []
BASE = 'https://balearicworks.es'
FORM_SETTINGS = json.loads((ROOT / 'src/form-settings.json').read_text())
PHONE = '+34 621 210 483'
MAP = 'https://www.google.com/maps/dir/?api=1&destination=Carrer%20Projecte%20Home%2C%203%2C%20Llevant%2C%2007007%20Palma%2C%20Illes%20Balears'


def node(page, key):
    value = DESIGN[page][key]
    USED.setdefault(page, {})[key] = value
    return value


def text(page, key):
    return node(page, key)['text']


def esc(s):
    return html.escape(str(s), quote=True)


def lines(s):
    return esc(s).replace('\n', '<br>')


def t(page, key):
    return lines(text(page, key))


def arrow():
    return '<span aria-hidden="true">↗</span>'


def link(label, url, cls='text-link', **attrs):
    extra = ''.join(f' {k.replace("_", "-")}="{esc(v)}"' for k, v in attrs.items())
    return f'<a class="{cls}" href="{esc(url)}"{extra}>{label}</a>'


def button(label='Enviar una consulta', url='/contacto/', inverse=False):
    return link(f'<span>{esc(label)}</span>{arrow()}', url, 'button' + (' button--inverse' if inverse else ''))


def brand(inverse=False):
    return f'<a class="brand" href="/" aria-label="Balearic Works · Inicio"><img src="/assets/web/simbolo{"-inverso" if inverse else ""}.svg" width="42.153" height="42.153" alt=""><span>Balearic Works</span></a>'


NAV = [('Servicios', '/servicios/'), ('Empresa', '/empresa/'), ('Artículos', '/articulos/'), ('Contacto', '/contacto/')]


def header(active=''):
    nav = ''.join(link(esc(label), url, 'nav-link', **({'aria_current': 'page'} if active == label else {})) for label, url in NAV)
    mobile = ''.join(f'<li>{link(esc(label) + arrow(), url, "mobile-nav__link")}</li>' for label, url in [('Inicio', '/')] + NAV)
    return f'''<a href="#contenido" class="skip-link">Saltar al contenido</a>
<header class="header"><div class="container header__row">{brand()}
<div class="header__location"><p class="eyebrow">Reformas y mantenimiento</p><p>Mallorca, Illes Balears</p></div>
<nav class="desktop-nav" aria-label="Navegación principal">{nav}{button('Pedir presupuesto')}</nav>
<a href="#menu" class="menu-toggle" id="menu-open" aria-controls="menu" aria-expanded="false">Menú</a></div></header>
<dialog id="menu" class="mobile-menu" aria-label="Menú principal"><div class="container"><div class="menu-header">{brand()}<button type="button" class="menu-close" id="menu-close">Cerrar</button></div><p class="eyebrow">Navegación</p><nav aria-label="Navegación móvil"><ul>{mobile}</ul>{button('Solicitar presupuesto')}</nav><p class="eyebrow menu-location">Mallorca / Illes Balears</p><div class="menu-legal">{legal_links()}</div></div></dialog>'''


def legal_links():
    return ' '.join(link(esc(label), url) for label, url in [('Aviso legal', '/aviso-legal.html'), ('Privacidad', '/privacidad.html'), ('Cookies', '/cookies.html')])


def footer():
    service_links = ''.join(link(esc(label), '/servicios/' + slug + '/') for label, slug in [('Reformas integrales', 'reformas-integrales-mallorca'), ('Mantenimiento de propiedades', 'mantenimiento-propiedades-mallorca'), ('Renovación de hoteles', 'renovacion-hoteles-mallorca'), ('Locales y oficinas', 'adecuacion-locales-oficinas-mallorca')])
    return f'''<footer class="footer"><div class="container"><div class="footer-grid">
<div class="footer-brand">{brand(True)}<p>Reformas integrales y mantenimiento de propiedades en Mallorca. Equipo y medios propios para viviendas, villas y espacios profesionales.</p><p class="small">Para particulares y profesionales.</p></div>
<nav class="footer-services" aria-label="Servicios"><h2 class="footer-label">Servicios</h2>{service_links}{link('Todos los servicios', '/servicios/')}</nav>
<nav class="footer-company" aria-label="Balearic Works"><h2 class="footer-label">Balearic Works</h2>{link('Empresa y equipo', '/empresa/')}{link('Solicitar presupuesto', '/contacto/')}{link('Artículos y guías', '/articulos/')}</nav>
<div class="footer-contact"><h2 class="footer-label">Contacto en Mallorca</h2><address>Carrer Projecte Home, 3<br>07007 Palma, Illes Balears</address>{link(PHONE, 'tel:+34621210483')}<p class="small">L–V · 09:00–21:00<br>Sábado · 09:00–15:00</p>{link('Contactar con el equipo', '/contacto/')}</div></div>
<div class="sustainability"><h2>Diseño web sostenible</h2><p>Diseñada con criterios de sencillez y eficiencia para reducir los datos transferidos y el consumo de recursos.</p></div>
<div class="footer-bottom"><p>© 2026 Balearic Works</p><nav aria-label="Información legal">{legal_links()}</nav><a class="design-credit" href="https://www.digitallestudi.com/">Site by <img src="/assets/web/credito-digital.svg" width="48.75" height="16.251" alt="Digitall"></a></div></div></footer>'''


def crop_style(image):
    cls = image['class']
    values = {}
    for prop, name in [('h', 'h'), ('top', 'y'), ('left', 'x'), ('w', 'w')]:
        match = re.search(r'(?:^| )' + prop + r'-\[(-?[\d.]+)%\]', cls)
        if match:
            values[name] = match.group(1) + '%'
    if not values:
        return {'h': '100%', 'y': '0%', 'x': '0%', 'w': '100%'}
    return dict({'h': '100%', 'y': '0%', 'x': '0%', 'w': '100%'}, **values)


def photo(page, key, alt, cls='', mobile=None, sizes='(min-width: 1440px) 616px, (min-width: 960px) 42vw, (min-width: 600px) calc((100vw - 120px) / 2), calc(100vw - 48px)', priority=False):
    data = node(page, key)
    image = data['images'][0]
    dfile = image['file']
    mimage = node(*mobile)['images'][0] if mobile else image
    mfile = mimage['file']
    desktop, small = crop_style(image), crop_style(mimage)
    style = ';'.join(f'--img-{k}:{v}' for k, v in desktop.items()) + ';' + ';'.join(f'--img-m{k}:{v}' for k, v in small.items())
    variants = IMAGES[dfile]['variants']
    src = variants[min(2, len(variants) - 1)]['src']
    srcset = ', '.join(f'{v["src"]} {v["width"]}w' for v in variants)
    def responsive_source(file, variants_key, media=''):
        candidates=IMAGES[file].get(variants_key,[])
        if not candidates:return ''
        mime='image/avif' if variants_key=='avif_variants' else 'image/webp'
        attr=' media="'+media+'"' if media else ''
        image_sizes='calc(100vw - 48px)' if media else sizes
        return '<source type="'+mime+'"'+attr+' srcset="'+', '.join(f'{v["src"]} {v["width"]}w' for v in candidates)+'" sizes="'+image_sizes+'">'
    source=''
    if mfile!=dfile:
        source+=responsive_source(mfile,'avif_variants','(max-width: 959px)')+responsive_source(mfile,'variants','(max-width: 959px)')
    source+=responsive_source(dfile,'avif_variants')
    info = IMAGES[dfile]
    priority_attr = ' fetchpriority="high"' if priority else ''
    return f'<figure class="media {cls}" style="{style}" data-figma="{esc(key)}"><picture>{source}<img src="{src}" srcset="{srcset}" sizes="{sizes}" width="{info["width"]}" height="{info["height"]}" alt="{esc(alt)}" loading="{"eager" if priority else "lazy"}" decoding="async"{priority_attr}></picture></figure>'


def breadcrumbs(items):
    content = [link('Inicio', '/')]
    for label, url in items:
        content.append('<span aria-hidden="true">/</span>')
        content.append(link(esc(label), url) if url else f'<span aria-current="page">{esc(label)}</span>')
    return '<nav class="breadcrumbs" aria-label="Ruta de navegación">' + ''.join(content) + '</nav>'


def editorial(label, content, cls='', id=''):
    return f'<section class="section {cls}"' + (f' id="{id}"' if id else '') + f'><div class="container section-inner"><div class="editorial"><p class="eyebrow">{label}</p><div class="section-content">{content}</div></div></div></section>'


def hero(page, title, intro, picture=None, crumb=None, cta_label=None, cls=''):
    lead = f'<p class="intro">{t(page, intro)}</p>'
    if cta_label:
        lead += button(text(page, cta_label))
    row = f'<div class="hero-row"><div class="hero-copy">{lead}</div>{picture}</div>' if picture else lead
    return f'<section class="hero-section {cls}"><div class="container">{breadcrumbs(crumb or [])}<h1>{t(page, title)}</h1>{row}</div></section>'


def direct_channels(email=False):
    return f'''<div class="direct-channels"><div><p class="eyebrow">Llámanos</p>{link(PHONE, 'tel:+34621210483', 'channel-link')}<p class="small muted">L–V · 09:00–21:00 · Sábado · 09:00–15:00</p></div><div><p class="eyebrow">WhatsApp</p>{link('Escríbenos ' + arrow(), 'https://wa.me/34621210483', 'channel-link', target='_blank', rel='noopener noreferrer')}</div>{('<div><p class="eyebrow">Correo electrónico</p>' + link('info@balearicworks.es', 'mailto:info@balearicworks.es', 'channel-link') + '</div>') if email else ''}</div>'''


def cta(intro, number='05', extra=False):
    return f'<section class="cta" id="contacto"><div class="container cta-grid"><div class="cta-copy"><p class="eyebrow">{number} / Hablemos</p><h2>Cuéntanos<br>qué necesitas.</h2><p class="intro">{intro}</p>{button(inverse=True)}{link("Conocer nuestros servicios", "/servicios/") if extra else ""}</div>{direct_channels()}</div></section>'


SERVICES = [
    dict(slug='reformas-integrales-mallorca', name='Reformas de viviendas y villas', page='7:1068', mobile='7:1169', title='7:1091', intro='7:1094', button='7:1096', image='7:1098', mimage='7:1191', scope='7:1104', note='7:1111', pairs=[('7:1106','220:2220'),('7:1108','220:2222'),('7:1110','220:2224')], steps=[('7:1123','7:1124'),('7:1128','7:1129'),('7:1133','7:1134'),('7:1138','7:1139')], faq=[('7:1154','7:1155'),('7:1157','7:1158'),('220:2226','220:2227')], cta='220:2235', home=('169:2370','169:2371','169:2368','185:2341','182:2401'), listing=('205:2228','205:2229','205:2226','205:2304','205:2263')),
    dict(slug='mantenimiento-propiedades-mallorca', name='Mantenimiento de propiedades', page='7:1262', mobile='7:1361', title='7:1285', intro='7:1288', button='7:1290', image='7:1292', mimage='7:1383', scope='7:1298', note='7:1305', pairs=[('7:1300','220:2286'),('7:1302','220:2288'),('7:1304','220:2290')], steps=[('7:1315','7:1316'),('7:1320','7:1321'),('7:1325','7:1326'),('7:1330','7:1331')], faq=[('7:1346','7:1347'),('7:1349','7:1350'),('220:2292','220:2293')], cta='220:2301', home=('7:123','7:124','180:2375','185:2342','182:2405'), listing=('205:2237','205:2238','205:2235','205:2312','205:2266')),
    dict(slug='renovacion-hoteles-mallorca', name='Renovación de hoteles', page='7:1833', mobile='7:1932', title='7:1856', intro='7:1859', button='7:1861', image='7:1863', mimage='7:1954', scope='7:1869', note='7:1876', pairs=[('7:1871','220:2352'),('7:1873','220:2354'),('7:1875','220:2356')], steps=[('7:1886','7:1887'),('7:1891','7:1892'),('7:1896','7:1897'),('7:1901','7:1902')], faq=[('7:1917','7:1918'),('7:1920','7:1921'),('220:2358','220:2359')], cta='220:2367', home=('145:2151','145:2152','180:2377','185:2343','182:2409'), listing=('205:2246','205:2247','205:2244','205:2320','205:2269')),
    dict(slug='adecuacion-locales-oficinas-mallorca', name='Adecuación de locales y oficinas', page='7:2023', mobile='7:2122', title='7:2046', intro='7:2049', button='7:2051', image='7:2053', mimage='7:2144', scope='7:2059', note='7:2066', pairs=[('7:2061','220:2418'),('7:2063','220:2420'),('7:2065','220:2422')], steps=[('7:2076','7:2077'),('7:2081','7:2082'),('7:2086','7:2087'),('7:2091','7:2092')], faq=[('7:2107','7:2108'),('7:2110','7:2111'),('220:2424','220:2425')], cta='220:2433', home=('145:2159','145:2160','180:2379','185:2344','182:2413'), listing=('205:2255','205:2256','205:2253','205:2328','205:2272')),
]


def service_url(s):
    return '/servicios/' + s['slug'] + '/'


def service_rows(home=False):
    page, mpage = ('7:71','7:204') if home else ('7:328','7:429')
    rows = []
    for i, s in enumerate(SERVICES):
        title, desc, image, mimage, last = s['home' if home else 'listing']
        scope = '' if home else '<div class="scope-summary"><p class="eyebrow">Alcance orientativo</p><p>' + t(page,last) + '</p></div>'
        label = text(page,last) if home else 'Ver ' + ['reformas integrales', 'mantenimiento', 'renovación de hoteles', 'locales y oficinas'][i] + ' ↗'
        img = photo(page,image,s['name'] + ': trabajos en el inmueble','service-image',mobile=(mpage,mimage),sizes=f'(min-width: 960px) {224 if home else 300}px, calc(100vw - 48px)')
        rows.append(f'<article class="service-row"><span class="eyebrow service-number">0{i+1}</span>{img}<div class="service-copy"><h3>{t(page,title)}</h3><p>{t(page,desc)}</p>{scope}{link(esc(label),service_url(s))}</div></article>')
    return '<div class="service-list' + (' service-list--full' if not home else '') + '">' + ''.join(rows) + '</div>'


def pairs(page, rows, cls=''):
    return '<div class="paired-list '+cls+'">' + ''.join(f'<div><h3>{t(page,q)}</h3><p>{t(page,a)}</p></div>' for q,a in rows) + '</div>'


def process(page, steps):
    return '<ol class="process-list">' + ''.join(f'<li><span class="eyebrow">0{i+1}</span><h3>{t(page,q)}</h3><p>{t(page,a)}</p></li>' for i,(q,a) in enumerate(steps)) + '</ol>'


def home(articles):
    page='7:71'
    picture=photo(page,'7:102','Obra en Mallorca: equipo y medios de ejecución','home-hero',mobile=('7:204','7:226'),priority=True)
    result=f'<section class="hero-section home-hero-section"><div class="container"><p class="eyebrow">{t(page,"7:93")}</p><h1>{t(page,"7:94")}</h1><div class="hero-row"><div class="hero-copy"><p class="eyebrow">{t(page,"7:97")}</p><p class="intro">{t(page,"7:98")}</p>{button("Cuéntanos qué necesitas")}</div>{picture}</div><p class="eyebrow hero-bottom">{t(page,"7:103")}</p></div></section>'
    result+=editorial('01 / Servicios','<h2>'+t(page,'7:109')+'</h2>'+service_rows(True)+link('Ver todos los servicios ↗','/servicios/'),'sand','servicios')
    cards=[]
    for image,mimage,title,desc in [('7:136','7:260','7:137','7:138'),('7:140','7:264','7:141','7:142'),('7:144','7:268','7:145','7:146')]:
        cards.append('<div>'+photo(page,image,{'7:136':'Técnico revisando planos para planificar los trabajos','7:140':'Fachada de un edificio con andamios','7:144':'Grúa araña realizando una maniobra en un patio de obra'}[image],'capacity-image',mobile=('7:204',mimage),sizes='(min-width: 1440px) 342px, (min-width: 1280px) calc((100vw - 416px) / 3), (min-width: 960px) calc((100vw - 364px) / 3), (min-width: 600px) calc((100vw - 112px) / 2), calc(100vw - 48px)')+'<h3 class="eyebrow">'+t(page,title)+'</h3><p>'+t(page,desc)+'</p></div>')
    content='<h2>'+t(page,'7:133')+'</h2><div class="three-columns capacity-cards">'+''.join(cards)+'</div><div class="company-intro"><h2>'+t(page,'7:149')+'</h2><p>'+t(page,'7:150')+'</p>'+link('Conocer la empresa ↗','/empresa/')+'</div>'
    result+=editorial('02 / Capacidad',content)
    faq=pairs(page,[('7:162','7:163'),('7:167','7:168'),('7:172','7:173'),('7:177','7:178'),('187:2344','187:2345')],'home-questions')
    top='<div class="questions-heading"><h2>'+t(page,'7:157')+'</h2>'+photo(page,'7:158','Planificación y coordinación de los trabajos','planning-image',mobile=('7:204','7:282'),sizes='(min-width: 960px) 216px, calc(100vw - 48px)')+'</div>'
    result+=editorial('03 / Cómo trabajamos',top+faq+link('Cuéntanos qué necesitas','/contacto/'))
    result+=editorial('04 / Artículos','<h2>'+t('7:71','130:2079')+'</h2><p>Guías para preparar una intervención y entender cómo se ejecutan los trabajos.</p>'+article_cards(articles,True)+link('Explorar artículos','/articulos/'))
    result+=cta(text(page,'7:198'))
    return result


def services():
    page='7:328'
    result=hero(page,'7:351','7:354',crumb=[('Servicios',None)])
    result+=editorial('01 / Servicios','<h2>Elige el servicio que necesitas.</h2>'+service_rows(),'sand')
    content='<h2>'+t(page,'7:411')+'</h2><p class="intro">'+t(page,'7:412')+'</p><ul class="simple-list">'+''.join('<li>'+t(page,key)+'</li>' for key in ['7:414','7:416','7:418'])+'</ul>'+link('Conocer la empresa ↗','/empresa/')
    return result+editorial('02 / Coordinación',content)+cta('Cuéntanos qué quieres reformar o mantener en Mallorca. Te ayudamos a definir el siguiente paso.','03')


def service_detail(s):
    p=s['page']
    image=photo(p,s['image'],s['name']+' en Mallorca','detail-hero',mobile=(s['mobile'],s['mimage']),priority=True)
    result=hero(p,s['title'],s['intro'],image,[('Servicios','/servicios/'),(s['name'],None)],s['button'])
    result+=editorial('01 / Alcance','<h2>'+t(p,s['scope'])+'</h2>'+pairs(p,s['pairs'],'scope-pairs')+'<p>'+t(p,s['note'])+'</p>','sand')
    result+=editorial('02 / Proceso','<h2>Cómo organizamos<br>la intervención.</h2>'+process(p,s['steps']))
    result+=editorial('03 / Antes de empezar','<h2>Antes de empezar.</h2>'+pairs(p,s['faq'],'faq-pairs')+link('Ver todos los servicios','/servicios/'))
    return result+cta(text(p,s['cta']),'04')


def company():
    p='7:522'
    image=photo(p,'7:552','Replanteo robotizado con HP SitePrint','detail-hero',mobile=('7:654','7:676'),priority=True)
    result=hero(p,'7:545','7:548',image,[('Empresa',None)],'7:550')
    cards='<div class="three-columns team-cards">'+''.join('<div><h3>'+t(p,a)+'</h3><p>'+t(p,b)+'</p></div>' for a,b in [('7:566','7:567'),('7:573','7:574'),('7:580','7:581')])+'</div>'
    result+=editorial('01 / Equipo','<h2>'+t(p,'7:558')+'</h2><p class="intro">'+t(p,'7:559')+'</p>'+photo(p,'223:2217','Fachada con andamios: preparación de los medios de ejecución','team-wide',mobile=('7:654','223:2252'),sizes='(min-width: 960px) 76vw, calc(100vw - 48px)')+cards)
    media='<div class="equipment-grid">'+photo(p,'223:2219','Grúa araña en una intervención','equipment-image',mobile=('7:654','223:2254'),sizes='(min-width: 960px) 440px, calc(100vw - 48px)')+pairs(p,[('223:2222','223:2223'),('223:2225','223:2226'),('223:2228','223:2229')],'equipment-pairs')+'</div>'
    result+=editorial('02 / Medios propios','<h2>'+t(p,'7:602')+'</h2>'+media,'sand')
    result+=editorial('03 / Capacidad técnica','<h2>'+t(p,'7:587')+'</h2>'+pairs(p,[('7:589','7:590'),('7:592','7:593'),('7:595','7:596')]))
    result+=editorial('04 / Colaboración','<h2>'+t(p,'7:623')+'</h2>'+process(p,[('7:627','7:628'),('7:632','7:633'),('7:637','7:638')])+link('Conocer nuestros servicios','/servicios/'))
    return result+cta(text(p,'223:2237'))


def field(label,name,type='text',required=False,options=None,placeholder='',wide=False,autocomplete=''):
    attr=f'id="f-{name}" name="{name}"' + (' required' if required else '')
    if autocomplete: attr+=' autocomplete="'+autocomplete+'"'
    if options is not None:
        control=f'<select {attr}>'+''.join('<option value="'+esc(value)+'">'+esc(title)+'</option>' for value,title in options)+'</select>'
    elif type=='textarea':control=f'<textarea {attr} rows="4" maxlength="4000" placeholder="{esc(placeholder)}"></textarea>'
    else:control=f'<input {attr} type="{type}" maxlength="{80 if name=="nombre" else 160}" placeholder="{esc(placeholder)}">'
    return f'<div class="field {"field--wide" if wide else ""}"><label for="f-{name}">{esc(label)}</label>{control}</div>'


def contact():
    p='7:778'
    location='<div class="location"><p class="eyebrow">Ubicación / Palma</p><h2>Palma, Mallorca</h2><address>Carrer Projecte Home, 3<br>07007 Palma, Illes Balears</address>'+link('Abrir ubicación en mapas '+arrow(),MAP,target='_blank',rel='noopener noreferrer')+'</div>'
    fields=field('Nombre *','nombre',required=True,wide=True,autocomplete='name')+'<p class="form-note field--wide" id="contact-rule">Teléfono o correo: facilita al menos uno para que podamos responderte.</p>'+field('Teléfono / WhatsApp','telefono','tel',autocomplete='tel')+field('Correo electrónico','email','email',autocomplete='email')
    fields+=field('Servicio *','proyecto',required=True,options=[('','Selecciona un servicio')]+[(s['name'],s['name']) for s in SERVICES]+[('Otra consulta / Sin definir','Otra consulta / No lo tengo claro')])
    fields+=field('Municipio del inmueble *','municipio',required=True,placeholder='Municipio o «Por confirmar»')+field('Empresa (opcional)','empresa',autocomplete='organization')+field('Plazo orientativo','plazo',options=[('Sin definir','Sin definir'),('Lo antes posible','Lo antes posible'),('1–3 meses','1–3 meses'),('3–6 meses','3–6 meses'),('Más adelante','Más adelante')])+field('Qué necesitas *','mensaje','textarea',True,placeholder='Qué quieres reformar o mantener y el estado del inmueble.',wide=True)
    form_action = '' if PREVIEW else ' action="'+esc(FORM_SETTINGS['endpoint'])+'"'
    hidden_fields = '' if PREVIEW else '<input type="hidden" name="access_key" value="'+esc(FORM_SETTINGS['access_key'])+'"><input type="hidden" name="subject" value="Solicitud web · Balearic Works"><input type="hidden" name="from_name" value="Balearic Works · Web"><input type="hidden" name="redirect" value="'+BASE+'/solicitud-enviada/"><input type="hidden" name="consentimiento" value="Acepta la política de privacidad"><input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off" hidden>'
    review_note = '<p class="review-note field--wide">Previsualización: este formulario permite revisar los campos y la validación; no envía datos.</p>' if PREVIEW else ''
    form=f'''<form method="post"{form_action} id="formulario" class="contact-form" data-preview="{str(PREVIEW).lower()}" aria-labelledby="form-title" aria-describedby="contact-rule">{hidden_fields}<h2 id="form-title">Envíanos tu consulta</h2><p class="form-note field--wide">Los campos con * son obligatorios.</p>{fields}
<fieldset class="field--wide contact-preference" hidden><legend>¿Cómo prefieres que te contactemos?</legend>{''.join('<label><input type="radio" name="via" value="'+v+'"> '+v+'</label>' for v in ['Teléfono','WhatsApp','Correo'])}</fieldset>
<label class="consent field--wide"><input type="checkbox" name="privacidad" required><span>He leído la {link('política de privacidad','/privacidad.html')} y acepto que Balearic Building Works, S.L. Unipersonal trate mis datos para responder a mi solicitud. *</span></label>
<div class="form-actions field--wide"><button class="button" type="submit"><span>Enviar consulta</span>{arrow()}</button><p class="form-note">{t(p,'166:2307')}</p></div>
<p class="form-status field--wide" id="form-status" role="status" tabindex="-1" hidden></p>
<p class="form-legal field--wide">Información básica sobre protección de datos. Responsable: Balearic Building Works, S.L. Unipersonal. Finalidad: atender tu solicitud y, en su caso, elaborar un presupuesto. Base jurídica: tu consentimiento. Derechos: acceso, rectificación, supresión y otros, escribiendo a info@balearicworks.es. Más información en la {link('política de privacidad','/privacidad.html')}.</p>
{review_note}</form>'''
    mobile_location=location.replace('class="location"','class="location location--mobile"')
    result='<section class="contact-section"><div class="container">'+breadcrumbs([('Contacto',None)])+'<div class="contact-grid"><div class="contact-copy"><h1>Cuéntanos<br>qué necesitas.</h1><p class="intro">'+t(p,'7:802')+'</p>'+direct_channels(True)+location+'</div>'+form+mobile_location+'</div></div></section>'
    cards='<div class="three-columns after-send">'+''.join('<div><span class="eyebrow">0'+str(i+1)+'</span><h3>'+t(p,a)+'</h3><p>'+t(p,b)+'</p></div>' for i,(a,b) in enumerate([('196:2359','196:2360'),('196:2363','196:2364'),('196:2367','196:2368')]))+'</div>'
    return result+editorial('Después del envío','<h2>Qué sucede después.</h2>'+cards)


def article_url(a):
    return '/articulos/'+a['slug']+'/'


def article_cards(articles,home_page=False):
    thumb_sizes='(min-width: 1440px) 342px, (min-width: 1280px) calc((100vw - 416px) / 3), (min-width: 960px) calc((100vw - 364px) / 3), (min-width: 600px) calc((100vw - 112px) / 2), calc(100vw - 48px)' if home_page else '(min-width: 1440px) 422px, (min-width: 960px) calc((100vw - 176px) / 3), (min-width: 600px) calc((100vw - 112px) / 2), calc(100vw - 48px)'
    cards=[]
    for i,a in enumerate(articles):
        index_page='129:2437'
        key=['I228:2220;145:2190','I228:2229;145:2190'][i]
        mkey=['I228:2271;145:2190','I228:2280;145:2190'][i]
        img=photo(index_page,key,a['image']['alt'],'article-thumbnail',mobile=('129:2463',mkey),sizes=thumb_sizes)
        cards.append('<article class="article-card">'+link(img,article_url(a),'image-link',aria_label=a['title'])+'<p class="eyebrow">'+esc(a['category'])+'</p><h3>'+link(esc(a['title']),article_url(a))+'</h3><p>'+esc(a['summary'])+'</p><p class="small muted">Guía práctica</p><p class="small muted">3 min de lectura</p></article>')
    if True:  # Keep the approved third column as a clearly labelled upcoming guide.
        img=photo('129:2437','I228:2238;145:2190','Detalle del inmueble: conservación y mantenimiento','article-thumbnail',mobile=('129:2463','I228:2289;145:2190'),sizes=thumb_sizes)
        cards.append('<article class="article-card article-card--upcoming">'+img+'<p class="eyebrow">Mantenimiento</p><h3>Qué revisar en el mantenimiento de una vivienda en Mallorca</h3><p>Cómo reunir incidencias y preparar una primera revisión del inmueble.</p><p class="small muted">Próximamente · Artículo en preparación</p></article>')
    return '<div class="three-columns article-grid">'+''.join(cards)+'</div>'


def article_index(articles):
    p='129:2437'
    heading=hero(p,'129:2569','129:2570',crumb=[('Artículos',None)],cls='article-index-hero')
    heading=heading.replace('<h1>','<p class="eyebrow">ARTÍCULOS / BALEARIC WORKS</p><h1>',1)
    return heading+f'<section class="section sand"><div class="container article-index"><p class="eyebrow">01 / Guías y consejos</p><h2>Guías para tu inmueble.</h2>{article_cards(articles)}</div></section>'+cta('Si estás preparando una reforma o necesitas mantener un inmueble en Mallorca, cuéntanos qué necesitas.','02',True)


def article_detail(a,articles):
    local=a['service']=='locales'
    p='129:2523' if local else '129:2480'
    m='129:2549' if local else '129:2506'
    cover=photo(p,'137:2234' if local else '229:2205',a['image']['alt'],'article-cover',mobile=(m,'137:2246' if local else '229:2207'),sizes='(min-width: 1440px) 1312px, (min-width: 960px) calc(100vw - 128px), calc(100vw - 48px)',priority=True)
    category=esc(a['category'])+' / Mallorca'
    head='<section class="article-shell"><div class="container"><div class="article-header">'+breadcrumbs([('Artículos','/articulos/'),('Locales y oficinas' if local else 'Reforma integral',None)])+'<p class="eyebrow">'+category+'</p><h1>'+esc(a['title'])+'</h1><p class="intro">'+esc(a['summary'])+'</p><p class="small muted">Por Balearic Works · 3 min de lectura<br>Guía práctica</p>'+cover+'<p class="small muted">'+t(p,'137:2235' if local else '137:2216')+'</p></div>'
    toc='<nav class="article-toc" aria-label="En este artículo"><p class="eyebrow">En este artículo</p>'+''.join(link(esc(s['title']),'#'+s['id']) for s in a['sections'])+'</nav>'
    sections=[]
    for s in a['sections']:
        content='<section id="'+s['id']+'"><h2>'+esc(s['title'])+'</h2>'+''.join('<p>'+esc(v)+'</p>' for v in s['paragraphs'])
        if s.get('showServiceLink'):
            service=SERVICES[3 if local else 0]
            content+='<p>'+link('Consulta nuestro servicio de '+('adecuación de locales y oficinas' if local else 'reformas integrales')+' en Mallorca.',service_url(service))+'</p>'
        sections.append(content+'</section>')
        if local and s['id']=='ejecucion':
            gallery='<div class="article-gallery">'
            for label,key,mkey in [('Antes','137:2239','137:2251'),('Después','137:2243','137:2255')]:
                gallery+='<div><p class="small muted">'+label+'</p>'+photo(p,key,'Estado '+('previo' if label=='Antes' else 'terminado')+' del local','gallery-image',mobile=(m,mkey),sizes='(min-width: 960px) 360px, calc(100vw - 48px)')+'<p class="small muted">'+('Estado previo mostrado en la publicación de locales y oficinas.' if label=='Antes' else 'Estado terminado mostrado en la misma publicación.')+'</p></div>'
            sections.append(gallery+'</div>')
    service=SERVICES[3 if local else 0]
    context='<aside class="article-consultation"><p class="eyebrow">De la lectura a tu inmueble</p><h2>¿Lo vemos en tu inmueble?</h2><p>Cuéntanos qué necesitas y en qué municipio de Mallorca está el inmueble.</p>'+link('Consultar mi proyecto','/contacto/')+link('Ver '+('adecuación de locales y oficinas' if local else 'reformas de viviendas y villas'),service_url(service))+'</aside>'+link('Volver a todos los artículos','/articulos/')+link('Inicio de Balearic Works','/')
    related=next((x for x in articles if x['slug']!=a['slug']),None)
    continuation='<aside class="related"><h2>Seguir leyendo</h2><h3>'+link(esc(related['title']),article_url(related))+'</h3></aside>' if related else ''
    return head+'<div class="reading-grid">'+toc+'<article class="reading-body">'+''.join(sections)+context+'</article></div>'+continuation+'</div></section>'


def legal_page(filename):
    original=(ROOT/'src/legal'/filename).read_text()
    match=re.search(r'<main\b[^>]*>(.*?)</main>',original,re.S)
    if not match: raise ValueError('Missing legal content: '+filename)
    # Keep the existing published legal text; style it with the shared shell.
    return '<main id="contenido" class="legacy-legal">'+match.group(1)+'</main>'


def state_page(success):
    title='Solicitud recibida.' if success else 'No se ha podido<br>enviar.'
    copy='Gracias por explicarnos qué necesitas. Hemos recibido tu solicitud.' if success else 'Tus datos se conservan en el formulario. Vuelve a intentarlo o utiliza otro canal de contacto.'
    action=button('Volver al inicio','/') if success else '<button class="button" type="button" id="return-to-form"><span>Volver al formulario</span>'+arrow()+'</button>'
    return '<section class="state-section"><div class="container"><p class="eyebrow">Contacto / '+('Confirmación' if success else 'Error')+'</p><h1>'+title+'</h1><p class="intro">'+copy+'</p>'+action+'</div></section>'


def shell(title,description,body,active='',path='/',raw_main=False):
    schema={'@context':'https://schema.org','@type':'HomeAndConstructionBusiness','@id':BASE+'/#empresa','name':'Balearic Works','url':BASE+'/','telephone':'+34621210483','email':'info@balearicworks.es','areaServed':{'@type':'Place','name':'Mallorca'},'address':{'@type':'PostalAddress','streetAddress':'Carrer Projecte Home, 3','postalCode':'07007','addressLocality':'Palma','addressRegion':'Illes Balears','addressCountry':'ES'}}
    title,description,schema,share=page_metadata(path,title,description,body,schema,SERVICES,ARTICLES,IMAGES,SEO,BASE)
    schema_json=json.dumps(schema,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    robots='noindex,nofollow' if PREVIEW else ('noindex,follow' if path in ['/solicitud-enviada/','/error-envio/','/404.html'] else 'index,follow')
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | Balearic Works</title><meta name="description" content="{esc(description)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{BASE+path}"><meta name="theme-color" content="#28306e">{share}<link rel="icon" type="image/svg+xml" href="/assets/web/simbolo.svg"><link rel="preload" as="font" href="/assets/fonts/figtree-latin-wght-normal.woff2" type="font/woff2" crossorigin><link rel="stylesheet" href="/css/site.css"><script src="/js/site.js" defer></script><script type="application/ld+json">{schema_json}</script></head><body data-preview="{'true' if PREVIEW else 'false'}">{header(active)}{body if raw_main else '<main id="contenido">'+body+'</main>'}{footer()}</body></html>'''


def relativize(markup,path):
    # Keep directory URLs compatible with both a custom domain and project Pages.
    depth=len(Path(path.strip('/')).parts) if path.endswith('/') else max(0,len(Path(path.strip('/')).parts)-1)
    prefix='../'*depth or './'
    return re.sub(r'(href|src|srcset)="(/[^"\n]*)"',lambda m:m[1]+'="'+re.sub(r'(^|, )/',lambda x:x[1]+prefix,m[2])+'"',markup)


def main():
    global PREVIEW, ARTICLES
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output')
    parser.add_argument('--production',action='store_true',help='Enable indexing and the existing form service; output remains isolated.')
    args=parser.parse_args()
    PREVIEW=not args.production
    out=(ROOT/(args.output or ('_site' if args.production else 'preview'))).resolve()
    if out==ROOT or ROOT not in out.parents:
        raise SystemExit('Use a build subdirectory; the live Pages root is never overwritten.')
    out.mkdir(parents=True,exist_ok=True)
    for part in ['assets/web','assets/fonts']:
        shutil.copytree(ROOT/part,out/part,dirs_exist_ok=True)
    for part in ['css','js']:(out/part).mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'src/site.css',out/'css/site.css')
    shutil.copyfile(ROOT/'src/site.js',out/'js/site.js')
    articles=[json.loads((ROOT/'content/articles'/name).read_text()) for name in ['adecuacion-locales-oficinas-mallorca.json','ejecucion-reforma-integral-mallorca.json']]
    ARTICLES=articles
    pages=[('/', 'Reformas y mantenimiento en Mallorca','Equipo y medios propios para reformas y mantenimiento de viviendas, villas y espacios profesionales en Mallorca.',home(articles),''),('/servicios/','Servicios de reformas y mantenimiento en Mallorca','Cuatro líneas de trabajo para viviendas, propiedades, hoteles, locales y oficinas en Mallorca.',services(),'Servicios'),('/empresa/','Equipo y medios propios para ejecutar tu obra en Mallorca','Conoce los oficios propios, los colaboradores y los medios técnicos de Balearic Works en Mallorca.',company(),'Empresa'),('/contacto/','Contacta con Balearic Works en Mallorca','Cuéntanos qué necesitas reformar o mantener en Mallorca. Contacto por teléfono, WhatsApp o formulario.',contact(),'Contacto'),('/articulos/','Artículos sobre reformas y mantenimiento en Mallorca','Guías para preparar una intervención y entender cómo se ejecutan los trabajos en tu inmueble.',article_index(articles),'Artículos')]
    for s in SERVICES:pages.append((service_url(s),text(s['page'],s['title']).replace('\n',' '),text(s['page'],s['intro']),service_detail(s),'Servicios'))
    for a in articles:pages.append((article_url(a),a['title'],a['description'],article_detail(a,articles),'Artículos'))
    pages.extend([('/solicitud-enviada/','Solicitud recibida','Confirmación de solicitud.',state_page(True),''),('/error-envio/','Error de envío','Vuelve al formulario para revisar tu solicitud.',state_page(False),'')])
    for filename,title in [('aviso-legal.html','Aviso legal'),('privacidad.html','Política de privacidad'),('cookies.html','Política de cookies')]:
        pages.append(('/'+filename,title,title+' de Balearic Works.',legal_page(filename),''))
    for path,title,description,body,active in pages:
        target=out/(path.lstrip('/')+'index.html' if path.endswith('/') else path.lstrip('/'))
        target.parent.mkdir(parents=True,exist_ok=True)
        markup=shell(title,description,body,active,path,path.endswith('.html'))
        target.write_text(relativize(markup,path))
    (out/'robots.txt').write_text('User-agent: *\nDisallow: /\n' if PREVIEW else 'User-agent: *\nAllow: /\n\nSitemap: '+BASE+'/sitemap.xml\n')
    if not PREVIEW:
        urls=[path for path,*_ in pages if path not in ['/solicitud-enviada/','/error-envio/']]
        (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+path+'</loc></url>' for path in urls)+'</urlset>\n')
        (out/'CNAME').write_text('balearicworks.es\n')
        (out/'.nojekyll').write_text('')
    (out/'404.html').write_text(relativize(shell('Página no encontrada','Esta página no está disponible.','<section class="state-section"><div class="container"><h1>Página no encontrada.</h1>'+button('Volver al inicio','/')+'</div></section>',path='/404.html'),'/404.html'))
    if not PREVIEW:
        error=(out/'404.html').read_text().replace('href="./','href="/').replace('src="./','src="/')
        (out/'404.html').write_text(error)
    # A compact, reproducible content reference, with no expiring asset URLs.
    DESIGN_FILE.write_text(json.dumps(USED,ensure_ascii=False,indent=2)+'\n')
    if PREVIEW:
        (out/'revision.html').write_text((ROOT/'src/revision.html').read_text())
    elif (out/'revision.html').exists():
        (out/'revision.html').unlink()
    print(f'{len(pages)} static pages built in {out}; '+('preview, submissions disabled.' if PREVIEW else 'production, existing form service enabled.'))


PREVIEW=True
if __name__=='__main__':main()
