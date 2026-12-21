"""Read the CV once and produce static HTML, paper pages, BibTeX and the CV PDF."""
import argparse
import base64
from html import escape as esc
from pathlib import Path
import os
import re
import shutil
import tomllib
from urllib.parse import urlparse
from make_pdf import make_pdf

ROOT = Path(__file__).resolve().parent
THEME = ROOT
DESIGN_FILES = ["theme.css", "circuit.js"]
FONT_FILES = ["DMSans_400Regular.ttf", "DMSans_700Bold.ttf", "Lora_400Regular.ttf", "Lora_700Bold.ttf",
              "lora-LICENSE.txt","dm-sans-LICENSE.txt"]
PDF = "Yousaf_Raza_CV.pdf"
ICONS = {
    'email':'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m3 6 9 7 9-7"/>',
    'download':'<path d="M12 2v13m-5-5 5 5 5-5M3 15v5h18v-5"/>',
    'external':'<path d="M5 19 19 5M5 5h14v14"/>',
    'scholar':'<path d="m1 9 11-5 11 5-11 5zM5 11v6q7 5 14 0v-6M22 10v7"/>',
    'code':'<path d="M8 6 2 12l6 6M16 6l6 6-6 6M14 3l-4 18"/>',
    'file':'<path d="M5 2h9l5 5v15H5zM14 2v6h5M9 12h6M9 16h6"/>',
}
SCRIPT = """<script>
document.querySelectorAll('details').forEach(box=>{
  const btn=box.querySelector('button'), code=box.querySelector('code');
  btn.hidden=false;
  btn.addEventListener('click',async()=>{
    try {await navigator.clipboard.writeText(code.textContent);btn.textContent='Copied'}
    catch {const s=window.getSelection();s.selectAllChildren(code);btn.textContent='Selected · press Ctrl+C or ⌘C'}
    setTimeout(()=>btn.textContent='Copy BibTeX',3500);
  });
});
</script>"""

def icon(k):
    return ('<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">'
            + ICONS[k] + '</svg>')

def bibtex(p):
    conf = p['conference']
    entries = [('title', '{'+p['title']+'}'), ('author',' and '.join(p['authors'])), ('year',str(p['year']))]
    if conf:
        entries.append(('booktitle',conf))
        if p['track']:
            entries.append(('note',p['track'].replace('&',r'\&')))
    else:
        entries.extend([('eprint',p['arxiv']),('archivePrefix','arXiv')])
    entries.append(('url',p['url']))
    body = ',\n'.join(f'  {k} = {{{v}}}' for k,v in entries)
    return '@'+('inproceedings' if conf else 'misc')+'{'+p['key']+',\n'+body+'\n}'

def enrich(data):
    seen=set()
    for p in data['papers']:
        if not re.fullmatch('[a-z0-9-]+',p['id']) or p['id'] in seen:
            raise ValueError('Use a unique lowercase, hyphenated paper id.')
        seen.add(p['id'])
        if not re.fullmatch(r'\d{4}\.\d{4,5}',p['arxiv']):
            raise ValueError('Enter an arXiv ID such as 2612.03340.')
        p['key']=p['authors'][0].split()[-1].lower()+str(p['year'])+p['id']
        p['url']='https://arxiv.org/abs/'+p['arxiv']
        p['pdf']='https://arxiv.org/pdf/'+p['arxiv']
        p['bib']=bibtex(p)
        p['path']='paper-'+p['id']+'.html'
        p['label']=p['venue']+' '+str(p['year'])
        local = ROOT/('paper-'+p['id']+'.pdf')
        if local.is_file():
            dest = out/local.name
            shutil.copyfile(local,dest)
            p['local_pdf']=local.name
            url=os.environ.get('PAGES_URL','').rstrip('/')
            if url.startswith('https://'):
                p['public_pdf']=url+'/'+local.name
    for links in [data.get('links',{}),*[p.get('resources',{}) for p in data['papers']]]:
        for url in links.values():
            if urlparse(url).scheme not in ('https','http') or not urlparse(url).netloc:
                raise ValueError(f'Check link {url}. Use full URLs.')

def document(title, description, header, main, *, paper=False, meta='', single=False):
    name=esc(profile['name'])
    css=f'<link rel="stylesheet" href="theme.css">'
    pdf=PDF
    if single:
        code=(THEME/'theme.css').read_text(encoding='utf-8')
        for f in THEME.glob('*.ttf'):
            code=code.replace(f.name,'data:font/ttf;base64,'+base64.b64encode(f.read_bytes()).decode())
        licenses='\n'.join(f.read_text(encoding='utf-8') for f in THEME.glob('*-LICENSE.txt'))
        css='<style>/*'+licenses+'*/\n'+code+'</style>'
        pdf='data:application/pdf;base64,'+base64.b64encode((out/PDF).read_bytes()).decode()
    initials=''.join(w[0] for w in name.split())
    homelink='index.html' if paper else '#top'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="{name}">
{meta}
{css}
</head>
<body id="top" class="{'paper' if paper else 'profile'}">
<header>
<a class="brand" href="{homelink}" aria-label="{name} home">{initials}</a>
<nav aria-label="Main">{header}
<a class="download" href="{pdf}" download="{PDF}" aria-label="Download CV as PDF">{icon('download')} Download CV</a>
</nav></header>
<main>{main}</main>
<footer><span>{name} &nbsp;·&nbsp; {esc(profile['university'])}</span><a href="#top">Back to top ↑</a></footer>
{SCRIPT}
</body></html>"""

def author_list(p):
    names = ', '.join(f'<strong>{esc(a)}</strong>' if a==profile['name'] else esc(a) for a in p['authors'])
    return f'<p class="authors citation_author">{names}</p>'

def actions(p, *, prefix='', single=False):
    pdf=prefix+p['local_pdf'] if 'local_pdf' in p and not single else p['pdf']
    links = {'PDF':pdf, 'arXiv':p['url'], **p['resources']}
    urls=''.join(f'<a href="{esc(url)}">{esc(n)} {icon("external")}</a>' for n,url in links.items())
    return f"""<div class="actions">{urls}
    <details><summary>BibTeX</summary><pre><code>{esc(p['bib'])}</code></pre>
    <button type="button" aria-live="polite" hidden>Copy BibTeX</button></details></div>"""

def article(p,single):
    track=f'<p class="track">{esc(p["track"])}</p>' if p['track'] else ''
    title_url=p['url'] if single else p['path']
    return f"""<article><div class="venue">{esc(p['label'])}{track}</div>
    <div><h3><a href="{esc(title_url)}">{esc(p['title'])}</a></h3>
    {author_list(p)}<p class="summary">{esc(p['summary'])}</p>
    {actions(p,single=single)}</div></article>"""

def home(single=False):
    name=profile['name']
    nav='<a href="#publications">Publications</a><a class="nav-mid" href="#education">Education</a>'
    email=esc(profile['email'])
    contacts=f'<a href="mailto:{email}">{icon("email")}{email}</a>'
    for key,url in data.get('links',{}).items():
        symbol={'GitHub':'code','Google Scholar':'scholar'}.get(key,'external')
        contacts+=f'<a href="{esc(url)}">{icon(symbol)}{esc(key)}</a>'
    illustration = '<div id="circuit"><noscript>In a role-aware circuit, an attention head can be kept for one token and pruned for another.</noscript></div>'
    if single:
        illustration += '<script>'+ (THEME/'circuit.js').read_text(encoding='utf-8') +'</script>'
    else:
        illustration += '<script src="circuit.js" defer></script>' 
    role=esc(profile['role'])
    university=esc(profile['university'])
    papers='\n'.join(article(p,single) for p in data['papers'])
    main=f"""<div class="hero" id="research">
    <div class="identity"><h1>{esc(name)}</h1>
    <p class="role">{role}<br><a href="https://www.uky.edu/">{university}</a></p>
    <p class="bio">{esc(profile['intro'])}</p>
    <div class="contacts">{contacts}</div></div>
    {illustration}</div>
    <section id="publications"><h2>Selected publications</h2>{papers}</section>"""
    for section,title in [('education','Education'),('teaching','Teaching'),('experience','Experience'),('awards','Awards')]:
        if not data.get(section): continue
        if section=='teaching':
            nav+='<a class="nav-mid" href="#teaching">Teaching</a>'
        main+=f'<section id="{section}"><h2>{title}</h2>'
        for entry in data[section]:
            title=entry.get('degree') or entry.get('title')
            org=entry.get('institution') or entry.get('organization','')
            if entry.get('place'): org+=' · '+entry['place']
            detail=f'<p class="detail">{esc(entry["detail"])}</p>' if entry.get('detail') else ''
            if entry.get('detail_url') and entry['detail_url'].startswith('https://'):
                detail=f'<p class="detail"><a href="{esc(entry["detail_url"])}">{esc(entry["detail"])}</a></p>'
            main+=f"""<div class="entry"><div class="dates">{esc(entry.get('dates',''))}</div>
            <div><h3>{esc(title)}</h3><p class="org">{esc(org)}</p>{detail}</div></div>"""
        main+='</section>'
    return document(name+' | '+profile['university'],name+' · '+profile['role']+'. '+profile['interests'],nav,main,single=single)

def paper_page(p):
    tags=[('citation_title',p['title'])]
    for author in p['authors']:
        given, last=author.rsplit(' ',1)
        tags.append(('citation_author',last+', '+given))
    tags.append(('citation_publication_date',str(p['year'])))
    if p['conference']: tags.append(('citation_conference_title',p['conference']))
    if p.get('public_pdf'): tags.append(('citation_pdf_url',p['public_pdf']))
    meta='\n'.join(f'<meta name="{key}" content="{esc(value)}">' for key,value in tags)
    label=' · '.join(filter(None,[p['label'],p['track'],'arXiv:'+p['arxiv']]))
    main=f"""<p class="kicker">{esc(label)}</p><h1>{esc(p['title'])}</h1>
    {author_list(p)}{actions(p)}
    <section><h2>{esc(p.get('abstract_label','Abstract'))}</h2><p>{esc(p['abstract'])}</p></section>"""
    return document(p['title'],p['summary'],'<a href="index.html#publications">← Publications</a>',main,paper=True,meta=meta)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'_site')
    parser.add_argument('--standalone',type=Path,help='Optional one-file HTML preview with embedded PDF')
    args=parser.parse_args()
    data=tomllib.loads((ROOT/'cv.toml').read_text(encoding='utf-8'))
    profile=data['profile']
    out=args.output
    if out.resolve()==ROOT:
        parser.error("Build into a separate folder, e.g. _site")
    out.mkdir(parents=True,exist_ok=True)
    enrich(data)
    for f in DESIGN_FILES+FONT_FILES:
        shutil.copyfile(THEME/f,out/f)
    make_pdf(data,out/PDF,THEME)
    (out/'index.html').write_text(home(),encoding='utf-8')
    for p in data['papers']:
        (out/p['path']).write_text(paper_page(p),encoding='utf-8')
    (out/'publications.bib').write_text('\n\n'.join(p['bib'] for p in data['papers'])+'\n',encoding='utf-8')
    if args.standalone: args.standalone.write_text(home(True),encoding='utf-8')
    print('Built',out/'index.html','and',out/PDF)
