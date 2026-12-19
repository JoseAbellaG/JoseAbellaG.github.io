"""Build the static site using Python 3 (standard library only)."""
import html
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
site = json.loads((ROOT / 'content/site.json').read_text(encoding='utf-8'))
archive = json.loads((ROOT / 'content/archive.json').read_text(encoding='utf-8'))
posts = [x for x in archive if x['tipo'] == 'post']
concepts = [x for x in archive if x['tipo'] == 'page']
e = html.escape
written = []

# Preserve source spellings, including historical forms in the blog.
SPECIES = re.compile(
    r'\b(?:Atherina boyeri|Balaenoptera musculus|Carpobrotus edulis|Cymodocea nodosa|'
    r'Eubalena glacialis|Globigerina bulloides|Grewingkia canadensis|(?:Homo|H\.) sapiens|'
    r'Microtus oeconomus|(?:Palaemon|P\.) (?:adspersus|adpersus|serratus|elegans|longirrostris)|'
    r'Paranthopus bosei|Pinus attenautta|Pontinus kuhlii|Syngnathus abaster|'
    r'Taxodium distichu[mn]|Tyrann?osaurus rex|Palaemon|Zostera marina|Branta bernicla(?: nigricans)?)\b',
    re.I)

def italicize_species(page):
    # Only format visible text. Keep existing emphasis and attributes intact.
    parts=re.split(r'(<head>.*?</head>|<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<em\b[^>]*>.*?</em>|<i\b[^>]*>.*?</i>|<[^>]+>)',page,flags=re.S|re.I)
    for i in range(0,len(parts),2):
        parts[i]=SPECIES.sub(r'<em>\g<0></em>',parts[i])
    return ''.join(parts)

def write(path, text):
    if path.endswith('.html'):
        text=italicize_species(text)
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding='utf-8')
    written.append(path)

def header(lang='en', alternate=None, current=''):
    es = lang == 'es'
    home = '/es/' if es else '/'
    labels = ['Perfil', 'Proyectos', 'Investigación', 'CV', 'Paleociencia blog', 'Contacto'] if es else ['About', 'Projects', 'Research', 'CV', 'Paleociencia blog', 'Contact']
    hrefs = [home+'#about', '/es/proyectos/' if es else '/projects/', RESEARCH[lang], '/es/cv.html' if es else '/cv.html', '/paleociencia/', home+'#contact']
    nav = ''.join(f'<a href="{h}"'+(' aria-current="page"' if t == current else '')+f'>{t}</a>' for h,t in zip(hrefs,labels))
    en_url = alternate if es and alternate else '/'
    es_url = alternate if not es and alternate else '/es/'
    if current in ('Projects','Proyectos'): en_url,es_url='/projects/','/es/proyectos/'
    elif current in ('Research','Investigación'): en_url,es_url=RESEARCH['en'],RESEARCH['es']
    elif es: es_url = '/es/cv.html' if current == 'CV' else ('/paleociencia/' if current == 'Paleociencia blog' else '/es/')
    elif current == 'CV': en_url='/cv.html'
    return f'''<a class="skip" href="#main">{'Saltar al contenido' if es else 'Skip to content'}</a>
<header class="site-header"><div class="wrap nav-wrap">
<a class="brand" href="{home}">Jose L. Abella Gutiérrez</a>
<button class="menu-toggle" aria-expanded="false" aria-controls="navigation">{'Menú' if es else 'Menu'}</button>
<nav class="navigation" id="navigation" aria-label="{'Navegación principal' if es else 'Main navigation'}">{nav}
<span class="language" aria-label="{'Idioma' if es else 'Language'}"><a href="{en_url}" lang="en" hreflang="en" {'aria-current="true"' if not es else ''}>EN</a><span aria-hidden="true">/</span><a href="{es_url}" lang="es" hreflang="es" {'aria-current="true"' if es else ''}>ES</a></span></nav></div></header>'''

def footer(lang='en'):
    return f'''<footer class="site-footer"><div class="wrap footer-inner"><span>Jose L. Abella Gutiérrez · {'Paleoecología, clima y medio ambiente' if lang=='es' else 'Paleoecology, climate & environment'}</span><span><a href="mailto:{e(site['email'])}">Email</a></span></div></footer>'''

SEO = {
    '/': ('Jose L. Abella Gutiérrez | Paleoecologist & Climate Consultant', 'Independent consultant in climate and water data analysis. I use tree rings and marine sediments to assess drought risk and support climate adaptation.'),
    '/es/': ('Jose L. Abella Gutiérrez | Paleoecólogo y consultor climático', 'Consultoría independiente en clima y agua. Analizo datos ambientales, anillos de árboles y sedimentos marinos para evaluar sequías y apoyar la adaptación climática.'),
    '/research/': ('Research in hydroclimate and marine ecology', 'Explore research by Jose L. Abella Gutiérrez on drought, water quality, Pacific climate variability and marine ecology, with figures and links to publications.'),
    '/es/investigacion/': ('Investigación en hidroclima y ecología marina', 'Artículos de Jose L. Abella Gutiérrez sobre sequías, calidad del agua, clima del Pacífico y ecología marina, con figuras y enlaces a las publicaciones.'),
    '/projects/': ('Climate and water projects', 'Explore projects on the Edwards Aquifer, Guadalupe River floods and aridity gradients, plus earlier work in paleoceanography and marine ecology.'),
    '/es/proyectos/': ('Proyectos de clima y agua', 'Proyectos sobre el acuífero Edwards, las inundaciones del río Guadalupe y los gradientes de aridez, además de estudios de paleoceanografía y ecología marina.'),
    '/cv.html': ('CV | Paleoecology and climate science', 'Education, research experience, scientific publications, funding and presentations by Jose L. Abella Gutiérrez, paleoecologist and independent consultant.'),
    '/es/cv.html': ('Currículum | Paleoecología y clima', 'Formación, trayectoria investigadora, publicaciones, proyectos y congresos de Jose L. Abella Gutiérrez. Currículum completo en inglés disponible para imprimir.')
}

def metadata(title, lang, path, description, alternate):
    base=site['url']
    url=base+path
    name=site['name']
    es=lang=='es'
    home=path in ('/','/es/')
    article=path.startswith('/paleociencia/articulos/')
    title,desc=SEO.get(path,(title,description or site[lang]['intro']))
    if not home:
        title+=' | '+('Paleociencia' if path.startswith('/paleociencia/') and path!='/paleociencia/' else name)
    desc=' '.join(desc.split())
    card=base+'/assets/profile-environment-'+lang+'.jpg'
    alt=name+' · '+site[lang]['role']
    person={'@type':'Person','@id':base+'/#person','name':name,'alternateName':['Jose Luis Abella Gutiérrez','J. Abella-Gutiérrez'],
            'url':base+'/','image':base+'/assets/profile.jpg','jobTitle':'Paleoecólogo y consultor independiente' if es else 'Paleoecologist and independent consultant',
            'description':site[lang]['intro'],'sameAs':[site['github'],'https://orcid.org/0000-0002-0220-3798','https://www.linkedin.com/in/jose-abella-guti%C3%A9rrez-ph-d-60061baa'],
            'knowsAbout':(['Paleoecología','Dendrocronología','Hidroclima','Paleoceanografía','Ecología marina','Análisis de datos ambientales'] if es else
                          ['Paleoecology','Dendrochronology','Hydroclimate','Paleoceanography','Marine ecology','Environmental data analysis'])}
    who={'@id':person['@id']}
    web={'@type':'WebSite','@id':base+'/#website','url':base+'/','name':name,'inLanguage':['en','es'],'publisher':who}
    page={'@type':'ProfilePage' if home else 'BlogPosting' if article else 'WebPage','@id':url+'#page','url':url,'name':title,'description':desc,'inLanguage':lang,'author':who,'isPartOf':{'@id':web['@id']}}
    if home: page['mainEntity']=who
    if article: page.update(headline=title.split(' | ')[0],image=card)
    data=json.dumps({'@context':'https://schema.org','@graph':[web,person,page]},ensure_ascii=False).replace('<',r'\u003c')
    tags=[f'<title>{e(title)}</title>',f'<meta name="description" content="{e(desc)}">',f'<link rel="canonical" href="{e(url)}">']
    if path=='/': tags.append('<meta name="google-site-verification" content="V5ulGLlr90UfENEeE_ISisdQ_TXSVYYxgS5prU5AZWU" />')
    if path=='/404.html': tags.append('<meta name="robots" content="noindex">')
    if alternate:
        en,spanish=(alternate,path) if es else (path,alternate)
        for code,target in [('en',en),('es',spanish),('x-default',en)]:
            tags.append(f'<link rel="alternate" hreflang="{code}" href="{base}{e(target)}">')
    og={'title':title,'description':desc,'url':url,'type':'article' if article else 'website','site_name':name,'locale':'es_ES' if es else 'en_US','image':card,'image:width':'1200','image:height':'630','image:type':'image/jpeg','image:alt':alt}
    tags.extend(f'<meta property="og:{k}" content="{e(v)}">' for k,v in og.items())
    tags.extend(f'<meta name="twitter:{k}" content="{e(v)}">' for k,v in dict(card='summary_large_image',title=title,description=desc,image=card,**{'image:alt':alt}).items())
    tags.append(f'<script type="application/ld+json">{data}</script>')
    return '\n'.join(tags)

def document(title, body, lang='en', path='/', description='', alternate=None, current=''):
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{metadata(title,lang,path,description,alternate)}
<meta name="theme-color" content="#234f43"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/site.css?v=research1"><script defer src="/assets/site.js?v=projects1"></script>
</head><body>{header(lang,alternate,current)}{body}{footer(lang)}</body></html>'''


RESEARCH={'en':'/research/', 'es':'/es/investigacion/'}
studies=json.loads((ROOT/'content/research.json').read_text(encoding='utf8'))
figures=[
    ('chiricahua', 'Drought in the Chiricahua Mountains and ocean oscillations', 'Sequías en las montañas Chiricahua y oscilaciones oceánicas'),
    ('california', 'Spring and fall sea surface temperatures off Baja California', 'Temperatura superficial del mar en primavera y otoño frente a Baja California'),
    ('streamwater', 'Municipal water, strontium ratios and urban growth', 'Agua municipal, isótopos de estroncio y crecimiento urbano')
]

def figure(i,lang):
    name,en,es=figures[i]
    return study_image(name+'.png',es if lang=='es' else en)

def study_image(filename,alt):
    url='/assets/'+e(filename)
    return f'<a class="study-figure" href="{url}"><img loading="lazy" src="{url}" alt="{e(alt)}"></a>'

def research_page(lang):
    es=lang=='es'
    title='Investigación' if es else 'Research'
    topics=[
        ('trees','Anillos de árboles y agua' if es else 'Tree rings & Water',(0,2)),
        ('oceans',site[lang]['research'][1][0],(1,)),
        ('marine-ecology','Ecología marina' if es else 'Marine ecology',(3,))
    ]
    links=[]
    sections=[]
    for slug,heading,group in topics:
        links.append(f'<a href="#{slug}">{e(heading)}</a>')
        rows=[]
        for study in sorted(studies,key=lambda x:x['year'],reverse=True):
            if study['topic'] not in group: continue
            paper=site['research_papers'][study['paper']] if 'paper' in study else study
            url=paper.get('url') or ('https://doi.org/'+paper['doi'] if paper.get('doi') else '')
            name=e(paper.get('title_'+lang) or paper['title'])
            if url: name=f'<a href="{e(url)}">{name}</a>'
            visual=figure(study['paper'],lang) if 'paper' in study else ''
            if 'image' in study:
                visual=study_image(study['image']['file'],study['image'][lang])
            rows.append(f'<article class="study"><div><p class="eyebrow">{study["year"]} · {e(study["author"])}</p><h3>{name}</h3><p>{e(study[lang])}</p></div>{visual}</article>')
        sections.append(f'<section class="section" id="{slug}"><div class="wrap"><h2>{e(heading)}</h2>{"".join(rows)}</div></section>')
    cv='/es/cv.html' if es else '/cv.html'
    label='Ver CV completo' if es else 'View full CV'
    body=f'<main id="main"><div class="page-head"><div class="wrap"><h1>{title}</h1><div class="actions topics">{"".join(links)}</div></div></div>{"".join(sections)}<div class="wrap"><a class="button secondary" href="{cv}">{label}</a></div></main>'
    return document(title,body,lang,RESEARCH[lang],alternate=RESEARCH['en' if es else 'es'],current=title)

projects = json.loads((ROOT/'content/projects.json').read_text(encoding='utf-8-sig'))
symbols = {
 'water':'M24 3Q9 21 9 29a15 15 0 0 0 30 0Q39 21 24 3ZM16 29q0 8 8 8',
 'flood':'M24 3 12 18h6L8 30h32L30 18h6ZM24 30v7M3 37q5-4 10 0t10 0t10 0t12 0M3 44q5-4 10 0t10 0t10 0t12 0',
 'sun':'M4 31h40M12 30a12 12 0 0 1 24 0M24 12V4M10 17l-5-5M38 17l5-5M8 37h21m5 0h6M16 43h19',
 'waves':'M3 14q5-7 10 0t10 0t10 0t12 0M3 24q5-7 10 0t10 0t10 0t12 0M3 34q5-7 10 0t10 0t10 0t12 0',
 'camera':'M4 14h10l4-6h12l4 6h10v26H4ZM34 26a10 10 0 1 1-20 0 10 10 0 1 1 20 0',
 'grass':'M4 43h40M24 43Q9 25 6 13Q21 19 24 43ZM24 43Q17 15 30 4Q32 24 24 43ZM24 43Q28 23 43 18Q38 35 24 43Z',
 'fish':'M4 24Q22 4 36 24Q22 44 4 24ZM36 24l9-10v20ZM15 22h2M23 13l6-6 2 11'
}

def project_section(lang,active=True,preview=False):
    es=lang=='es'
    label=('Proyectos activos' if es else 'Current projects') if active else ('Proyectos anteriores' if es else 'Past projects')
    cards=[]
    for item in projects:
        if item['active']!=active:continue
        name,question,summary=item[lang]
        icon=symbols[item['icon']]
        visual=f'<svg viewBox="0 0 48 48" aria-hidden="true"><path d="{icon}"/></svg>'
        if preview and item.get('photo'):
            fit='contain' if item.get('show_full_photo') else 'cover'
            visual=f'<img src="/assets/{item["photo"]}" alt="" loading="lazy" style="width:100%;aspect-ratio:3/2;object-fit:{fit};margin-bottom:20px">'
        prompt=f'<p class="prompt">{e(question)}</p>' if question else ''
        cards.append(f'''<article class="research-item project">
{visual}
<h3>{e(name)}</h3>{prompt}<p>{e(summary)}</p>
<div class="research-paper"><p>{e(item['org'])}{' · ' + e(item['year']) if item.get('year') else ''}</p></div></article>''')
    action=''
    if preview:
        href='/es/proyectos/' if es else '/projects/'
        action=f'<div class="actions"><a class="button secondary" href="{href}">{"Ver todos los proyectos" if es else "View all projects"} →</a></div>'
    anchor='projects' if active else 'past'
    return f'<section class="section" id="{anchor}"><div class="wrap"><h2>{label}</h2><div class="research-grid">{"".join(cards)}</div>{action}</div></section>'

def projects_page(lang):
    es=lang=='es'
    title='Proyectos' if es else 'Projects'
    path,other=('/es/proyectos/','/projects/') if es else ('/projects/','/es/proyectos/')
    links=('Activos','Anteriores') if es else ('Current','Past')
    body=f'''<main id="main"><section class="page-head"><div class="wrap"><h1>{title}</h1>
<div class="actions"><a class="button secondary" href="#projects">{links[0]}</a><a class="button secondary" href="#past">{links[1]}</a></div>
<div class="archive-tools" id="project-search" hidden><label class="search-group">{"Buscar proyectos" if es else "Search projects"}<input type="search" placeholder="{'Tema, institución o año' if es else 'Topic, institution or year'}"></label></div>
<p role="status" id="project-status"></p></div></section>
{project_section(lang)}{project_section(lang,False)}</main>'''
    return document(title,body,lang,path,alternate=other,current=title)

def home(lang):
    es=lang=='es'; d=site[lang];cv='/es/cv.html' if es else '/cv.html'
    research=''.join(f'<article class="research-item">{figure(i,lang)}<h3>{e(t)}</h3><p>{e(p)}</p><div class="research-paper"><a href="{e(paper["url"])}">{e(paper["title"])}</a><p>{e(paper["journal"])}</p></div></article>' for i,((t,p),paper) in enumerate(zip(d['research'],site['research_papers'])))
    featured=[next(x for x in posts if x['slug']==slug) for slug in ['anillos-de-arboles-y-las-sequias-de-norteamerica','como-la-fiebre-del-oro-cambio-las-mareas-en-la-bahia-de-san-francisco']]
    links=''.join(f'<a class="teaser-link" href="/paleociencia/articulos/{x["slug"]}.html"><small>{"Artículo en español" if es else "Article in Spanish"} · {x["fecha"][:4]}</small>{e(x["titulo"])}</a>' for x in featured)
    body=f'''<main id="main">
<section class="hero" id="about"><div class="wrap hero-grid"><div><p class="eyebrow">{"Perfil" if es else "About"}</p><h1>Jose L. Abella Gutiérrez</h1><p class="intro">{e(d["intro"])} {e(d["personal"])}</p><div class="actions"><a class="button" href="https://www.linkedin.com/in/jose-abella-guti%C3%A9rrez-ph-d-60061baa" rel="me">LinkedIn</a><a class="button secondary" href="https://orcid.org/0000-0002-0220-3798" rel="me">ORCID</a><a class="button secondary" href="{cv}">{'Ver CV' if es else 'View CV'}</a></div></div><img class="portrait" src="/assets/profile.jpg" width="400" height="400" alt="Jose L. Abella Gutiérrez"></div></section>
<section class="section" id="profile-details"><div class="wrap split"><div class="section-title"><h2>{e(d['about_title'])}</h2></div><div class="prose">{''.join('<p>'+e(p)+'</p>' for p in d['about'])}</div></div></section>
{project_section(lang,preview=True)}
<section class="section" id="research"><div class="wrap"><h2>{'Investigación' if es else 'Research'}</h2><div class="research-grid">{research}</div><div class="actions"><a class="button secondary" href="{RESEARCH[lang]}">{'Ver publicaciones' if es else 'View publications'}</a></div></div></section>
<section class="section archive-teaser"><div class="wrap split"><div><p class="eyebrow">Paleociencia · {'Archivo de divulgación' if es else 'Science communication archive'}</p><h2>{e(d['archive_title'])}</h2></div><div><p>{e(d['archive_intro'])}</p><a class="button" href="/paleociencia/">{'Explorar Paleociencia' if es else 'Explore Paleociencia (Spanish)'}</a><div class="archive-preview">{links}</div></div></div></section>
<section class="section" id="contact"><div class="wrap split"><div><p class="eyebrow">{'Contacto' if es else 'Contact'}</p><h2>{e(d['contact_title'])}</h2></div><div><p>{e(d['contact_intro'])}</p><a class="contact-email" href="mailto:{e(site['email'])}">{e(site['email'])}</a></div></div></section></main>'''
    return document('Paleoecology, climate & environment' if not es else 'Paleoecología, clima y medio ambiente',body,lang,'/es/' if es else '/',alternate='/' if es else '/es/')

def date_es(value):
    months=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
    y,m,d=value[:10].split('-');return f'{int(d)} de {months[int(m)-1]} de {y}'

def archive_index():
    cards=[]
    for x in posts:
        img=f'<img src="{x["image"]}" alt="" loading="lazy" width="480" height="300">' if x['image'] else '<div class="no-image" aria-hidden="true">Paleociencia</div>'
        summary=x['text'][:155].rsplit(' ',1)[0]+'…'
        cards.append(f'<a class="archive-card" href="/paleociencia/articulos/{x["slug"]}.html" data-year="{x["fecha"][:4]}" data-search="{e(x["titulo"]+" "+x["text"])}">{img}<time class="date" datetime="{x["fecha"][:10]}">{date_es(x["fecha"])}</time><h2>{e(x["titulo"])}</h2><p>{e(summary)}</p></a>')
    cs=''.join(f'<li><a href="/paleociencia/conceptos/{x["slug"]}.html">{e(x["titulo"])}</a></li>' for x in concepts)
    body=f'''<main id="main"><section class="page-head"><div class="wrap"><p class="eyebrow">Archivo de divulgación · 2016–2017</p><h1>Paleociencia</h1><p>Un blog de ciencia para entender el funcionamiento del planeta y su relación con la historia de la humanidad.</p><p>Este archivo conserva los artículos originales. El blog ya no se actualiza, pero sus historias siguen abiertas a la curiosidad.</p></div></section>
<section class="concept-section"><div class="wrap"><h2>Antes de viajar al pasado</h2><p>Una introducción a los archivos naturales, los indicadores y las técnicas que nos permiten reconstruir la historia del planeta.</p><ul class="concept-links">{cs}</ul></div></section>
<div class="wrap"><div class="archive-tools"><label class="search-group" for="archive-search">Buscar en los artículos<input type="search" id="archive-search" placeholder="Árboles, océanos, historia…" autocomplete="off"></label><label for="archive-year">Año<select id="archive-year"><option value="">Todos los años</option><option value="2017">2017</option><option value="2016">2016</option></select></label></div><p id="result-count" class="result-count" aria-live="polite">{len(posts)} artículos</p><div class="archive-grid">{''.join(cards)}</div><p class="empty-results" id="empty-results" hidden>No hay artículos con esa búsqueda. Prueba otra palabra o selecciona todos los años.</p></div></main>'''
    return document('Paleociencia — archivo de divulgación',body,'es','/paleociencia/',description='Archivo del blog Paleociencia: clima, archivos naturales e historia de la humanidad. Artículos en español de Jose L. Abella Gutiérrez.',current='Paleociencia blog')

def article(x):
    is_post=x['tipo']=='post';folder='articulos' if is_post else 'conceptos';path=f'/paleociencia/{folder}/{x["slug"]}.html'
    date=f'<time datetime="{x["fecha"][:10]}">{date_es(x["fecha"])}</time> · Jose L. Abella Gutiérrez' if is_post else 'Conceptos de paleociencia'
    content=x['html']
    content=re.sub(r'<div>\s*(?:Play|Pause)\s*</div>','',content)
    # Remove legacy empty wrappers and keep the original article wording and credits.
    for _ in range(4):content=re.sub(r'<(div|span|p)>\s*</\1>','',content)
    body=f'''<main id="main"><section class="page-head"><div class="wrap"><p class="eyebrow"><a href="/paleociencia/">Paleociencia</a> · {'Archivo' if is_post else 'Conceptos'}</p><h1>{e(x['titulo'])}</h1><p class="date">{date}</p></div></section><div class="article-wrap"><aside class="archive-note">{'Artículo original del archivo de Paleociencia (2016–2017). Se conserva su contenido y las referencias de aquella publicación.' if is_post else 'Contenido de divulgación conservado del sitio original de Paleociencia.'}</aside><article class="article-body">{content}</article><nav class="article-nav" aria-label="Navegación del archivo"><a href="/paleociencia/">Todos los artículos</a><a href="#main">Volver al inicio</a></nav></div></main>'''
    return path,document(x['titulo'],body,'es',path,description=x['text'] if len(x['text'])<=160 else x['text'][:157].rsplit(' ',1)[0]+'…',current='Paleociencia blog')

def cv(lang):
    es=lang=='es'
    content=(ROOT/'content/cv.html').read_text(encoding='utf-8')
    headings=[('EDUCATION','education','Formación'),('APPOINTMENTS','appointments','Experiencia'),('PUBLICATIONS (* indicates students mentored)','publications','Publicaciones'),('OTHER PUBLICATIONS AND REPORTS','reports','Otros trabajos e informes'),('RESEARCH FUNDING AND SCHOLARSHIPS','funding','Financiación y becas'),('RESEARCH TALKS AND PRESENTATIONS (2016 to present; * students mentored)','talks','Presentaciones')]
    headings.extend([('TEACHING AND OUTREACH','teaching','Docencia y divulgación'),('ADDITIONAL TRAINING','training','Formación complementaria'),('EARLY EXPERIENCE','early','Experiencia previa'),('SKILLS AND LANGUAGES','skills','Competencias e idiomas')])
    for text,anchor,translation in headings:
        plain='<strong>'+text+'</strong>'
        split='<strong>'+text.replace(' (',' </strong><strong>(')+'</strong>'
        content=content.replace(plain,f'<h2 id="{anchor}">{e(text)}</h2>').replace(split,f'<h2 id="{anchor}">{e(text)}</h2>')
    sidebar=''.join(f'<a href="#{anchor}">{translation if es else text.split(" (")[0].capitalize()}</a>' for text,anchor,translation in headings)
    body=f'''<main id="main"><section class="page-head"><div class="wrap"><p class="eyebrow">Curriculum vitae</p><h1>Jose L. Abella Gutiérrez</h1><p>{'Paleoecología · Paleoclima · Medio ambiente' if es else 'Paleoecology · Paleoclimate · Environment'}</p><p class="cv-note">{'CV en inglés · Diciembre de 2026.' if es else 'English CV · December 2026.'}</p><button class="button secondary print-button" data-print>{'Imprimir / guardar PDF' if es else 'Print / save PDF'}</button> <a class="button secondary" href="https://orcid.org/0000-0002-0220-3798">ORCID</a><p class="print-only">{e(site['email'])} · {site['url']}</p></div></section><div class="wrap cv-layout"><nav class="cv-sidebar" aria-label="{'Secciones del CV' if es else 'CV sections'}">{sidebar}</nav><article class="cv-body" lang="en">{content}</article></div></main>'''
    return document('Curriculum vitae',body,lang,'/es/cv.html' if es else '/cv.html',alternate='/cv.html' if es else '/es/cv.html',current='CV')

for lang,path in RESEARCH.items():
    write(path[1:]+'index.html',research_page(lang))
write('projects/index.html',projects_page('en'))
write('es/proyectos/index.html',projects_page('es'))
write('index.html',home('en'))
write('es/index.html',home('es'))
write('cv.html',cv('en'))
write('es/cv.html',cv('es'))
write('paleociencia/index.html',archive_index())
for x in archive:
    path,doc=article(x);write(path.lstrip('/'),doc)
write('404.html',document('Page not found', '<main class="wrap not-found" id="main"><p class="eyebrow">404</p><h1>This page has moved.</h1><p>Esta página no está disponible. Puedes volver al perfil o buscar en el archivo de Paleociencia.</p><div class="actions"><a class="button" href="/">Home / Inicio</a><a class="button secondary" href="/paleociencia/">Paleociencia</a></div></main>',path='/404.html'))
write('assets/favicon.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#234f43"/><g fill="none" stroke="#d5e7db" stroke-width="2"><circle cx="32" cy="32" r="23"/><circle cx="32" cy="32" r="16"/><circle cx="32" cy="32" r="9"/><path d="M32 9v14"/></g></svg>')
urls=[site['url']+'/'+p.replace('index.html','') for p in written if p.endswith('.html') and p!='404.html']
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml_escape(u)+'</loc></url>' for u in urls)+'</urlset>')
write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+site['url']+'/sitemap.xml\n')
print(f'Built {len(urls)} pages, plus 404, sitemap and assets. {len(posts)} posts / {len(concepts)} concepts.')
