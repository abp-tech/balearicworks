"""SEO metadata derived from the published content, without changing its layout."""
import html
from html.parser import HTMLParser
from urllib.parse import urljoin


class PageContent(HTMLParser):
    def __init__(self, markup):
        super().__init__();self.crumbs=[];self.in_crumbs=False;self.current=None;self.image=None
        self.feed(markup)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='nav' and a.get('class')=='breadcrumbs':self.in_crumbs=True
        if self.in_crumbs and (tag=='a' or (tag=='span' and a.get('aria-current')=='page')):
            self.current={'text':'','url':a.get('href')}
        if tag=='img' and self.image is None:self.image=a.get('src')
    def handle_data(self, data):
        if self.current is not None:self.current['text']+=data
    def handle_endtag(self, tag):
        if tag in ['a','span'] and self.current is not None:
            self.crumbs.append(self.current);self.current=None
        if tag=='nav':self.in_crumbs=False


def page_metadata(path, title, description, body, business, services, articles, images, overrides, base):
    override=overrides.get(path,{})
    title=override.get('title',title.rstrip('.'))
    description=override.get('description',description)
    canonical=base+path
    content=PageContent(body)
    image=base+'/assets/web/obra-mallorca-1280.webp'
    image_info=None
    if content.image:
        for info in images.values():
            if any(v['src']==content.image for v in info['variants']):
                image_info=info['variants'][-1];image=base+image_info['src'];break
    business={**business,'logo':{'@type':'ImageObject','url':base+'/assets/web/simbolo.svg'}}
    business.pop('@context',None)
    website={'@type':'WebSite','@id':base+'/#website','url':base+'/','name':'Balearic Works','inLanguage':'es-ES','publisher':{'@id':business['@id']}}
    page_type='ContactPage' if path=='/contacto/' else 'AboutPage' if path=='/empresa/' else 'CollectionPage' if path in ['/articulos/','/servicios/'] else 'WebPage'
    webpage={'@type':page_type,'@id':canonical+'#webpage','url':canonical,'name':title,'description':description,'inLanguage':'es-ES','isPartOf':{'@id':website['@id']},'about':{'@id':business['@id']}}
    graph=[business,website,webpage]
    if content.crumbs:
        crumbs={'@type':'BreadcrumbList','@id':canonical+'#breadcrumbs','itemListElement':[{'@type':'ListItem','position':i+1,'name':c['text'].strip(),'item':urljoin(base,c['url']) if c['url'] else canonical} for i,c in enumerate(content.crumbs)]}
        graph.append(crumbs);webpage['breadcrumb']={'@id':crumbs['@id']}
    service=next((s for s in services if path=='/servicios/'+s['slug']+'/'),None)
    if service:
        service_node={'@type':'Service','@id':canonical+'#servicio','url':canonical,'name':service['name']+' en Mallorca','description':description,'serviceType':service['name'],'areaServed':{'@type':'Place','name':'Mallorca'},'provider':{'@id':business['@id']}}
        graph.append(service_node);webpage['mainEntity']={'@id':service_node['@id']}
    article=next((a for a in articles if path=='/articulos/'+a['slug']+'/'),None)
    if article:
        article_node={'@type':'Article','@id':canonical+'#articulo','headline':article['title'],'description':article['description'],'image':[image],'inLanguage':'es-ES','mainEntityOfPage':{'@id':webpage['@id']},'author':{'@type':'Organization','name':'Balearic Works','url':base+'/empresa/'},'publisher':{'@id':business['@id']}}
        for date in ['datePublished','dateModified']:
            if article.get(date):article_node[date]=article[date]
        graph.append(article_node);webpage['mainEntity']={'@id':article_node['@id']}
    def meta(key,value):return '<meta property="'+key+'" content="'+html.escape(value,quote=True)+'">'
    share=''.join(meta(k,v) for k,v in [('og:type','article' if article else 'website'),('og:title',title+' | Balearic Works'),('og:description',description),('og:url',canonical),('og:site_name','Balearic Works'),('og:locale','es_ES'),('og:image',image),('og:image:alt',title)])
    if image_info:share+=meta('og:image:width',str(image_info['width']))+meta('og:image:height',str(image_info['height']))
    share+='<meta name="twitter:card" content="summary_large_image">'
    return title,description,{'@context':'https://schema.org','@graph':graph},share
