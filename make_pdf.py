"""Letter-size academic CV. Flowables keep each citation together as the CV grows."""
from xml.sax.saxutils import escape,quoteattr
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,Table,
                                TableStyle,HRFlowable,KeepTogether)

INK='#142944'
BODY='#24374f'
MUTED='#45586f'
BLUE='#154e9e'
RULE='#b7c4d3'
M=46
W=letter[0]-2*M

def para(text, size=10.8, leading=15, font='DM', color=BODY, **kw):
    style=ParagraphStyle('cv',fontName=font,fontSize=size,leading=leading,textColor=colors.HexColor(color),
                         splitLongWords=False,**kw)
    return Paragraph(text,style)

def link(url, label):
    return f'<link href={quoteattr(url)} color="{BLUE}">{escape(label)}</link>'

def row(l,r,rw=127,top=True):
    tb=Table([[l,r]],colWidths=[W-rw,rw])
    tb.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP' if top else 'BOTTOM'),
                          *[(x+'PADDING',(0,0),(-1,-1),0) for x in ['LEFT','RIGHT','TOP','BOTTOM']]]))
    return tb

def rule(color=RULE,w=.55):
    return HRFlowable(width='100%',thickness=w,color=colors.HexColor(color))

def heading(title):
    return [Spacer(1,23),para(title,15.5,20,'LoraB',INK,keepWithNext=True),Spacer(1,5),
            rule(),Spacer(1,9)]

def make_pdf(data,dest,fonts):
    for family,file,weight in [('DM','DMSans','400Regular'),('DMB','DMSans','700Bold'),
            ('Lora','Lora','400Regular'),('LoraB','Lora','700Bold')]:
        pdfmetrics.registerFont(TTFont(family,str(fonts/(file+'_'+weight+'.ttf'))))
    pdfmetrics.registerFontFamily('DM',normal='DM',bold='DMB')
    person=data['profile']
    name=person['name']
    def decorate(c,doc):
        c.setTitle(name+' | Curriculum Vitae')
        c.setAuthor(name)
        c.setSubject(person['interests'])
        if doc.page>1:
            c.setFillColor(colors.HexColor(MUTED)); c.setFont('DM',9)
            c.drawString(M,letter[1]-33,name+'    /    Curriculum Vitae')
            c.drawRightString(letter[0]-M,letter[1]-33,str(doc.page))
    doc=BaseDocTemplate(str(dest),pagesize=letter,showBoundary=0)
    doc.addPageTemplates([PageTemplate(id='CV',frames=[
        Frame(M,42,W,letter[1]-88,0,0,0,0,id='body')],onPage=decorate)])
    contact=[link('mailto:'+person['email'],person['email'])]
    extra=[link(url,label) for label,url in data.get('links',{}).items()]
    right=[para(escape(person['location']),10.5,16,color=MUTED,alignment=2),
           para(contact[0],10.5,16,alignment=2)]
    if extra: right.append(para(' &nbsp;·&nbsp; '.join(extra),10,16,alignment=2))
    head=[para(escape(name),32,39,'Lora',INK),Spacer(1,5),
          para(escape(person['role']),11.4,16,'DMB',INK),
          para(escape(person['university']),11.4,16)]
    story=[row(head,right,215,False),Spacer(1,14),rule(BLUE,1.45)]
    story+=[Spacer(1,17),para('Research focus',15.5,21,'LoraB',INK),Spacer(1,5),para(escape(person['interests']),11,16)]
    def block(key,label):
        if not data.get(key):return []
        items=[]
        for idx,e in enumerate(data[key]):
            group=heading(label) if idx==0 else [Spacer(1,11)]
            title=e.get('degree') or e.get('title')
            org=e.get('institution') or e.get('organization','')
            place='  ·  '+escape(e['place']) if e.get('place') else ''
            date=escape(e.get('dates',''))
            width=max(88,pdfmetrics.stringWidth(date,'DMB',10)+10)
            group.append(row(para(escape(title),11.5,16,'DMB',INK),
                             para(date,10,16,'DMB',BLUE,alignment=2),width))
            if org: group.append(para(escape(org)+place))
            if e.get('detail'):
                detail=link(e['detail_url'],e['detail']) if e.get('detail_url','').startswith('https://') else escape(e['detail'])
                group.append(para(detail,10.4,14.5,color=MUTED))
            items.append(KeepTogether(group))
        return items
    story+=block('education','Education')
    for i,p in enumerate(data['papers']):
        group=heading('Selected publications') if i==0 else [Spacer(1,19)]
        authors=', '.join('<b>'+escape(a)+'</b>' if a==name else escape(a) for a in p['authors'])
        venue=' · '.join(filter(None,[p['label'],p['track']]))
        group+=[para(f'<link href={quoteattr(p["pdf"])}>{escape(p["title"])}</link>',12.1,16.5,'DMB',INK),
                Spacer(1,3),para(authors,10.5,14.8),Spacer(1,2),
                para('<b>'+escape(venue)+'</b> &nbsp;·&nbsp; '+link(p['url'],'arXiv:'+p['arxiv']),10.1,14.5,color=BLUE)]
        if p.get('finding'):
            group+=[Spacer(1,5),para(escape(p['finding']),10.8,15.8,color=BODY)]
        story.append(KeepTogether(group))
    for key,label in [('teaching','Teaching'),('experience','Experience'),('awards','Awards')]:
        story+=block(key,label)
    doc.build(story)
