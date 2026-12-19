"""Draw the two vector figures. Only the benchmark figure uses measured data."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from statistics import median
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab
import csv
fonts = Path(reportlab.__file__).parent/'fonts'
for name in ['Vera','VeraBd']:
    pdfmetrics.registerFont(TTFont(name, str(fonts/(name+'.ttf'))))
here=Path(__file__).resolve().parent
ink='#142D42'
teal='#006E6A'
rust='#AD461F'
grey='#526676'
line='#BBC9CE'
mist='#EEF4F5'
def page(file,h):
    c=canvas.Canvas(str(here/file),pagesize=(452,h),invariant=1, pageCompression=1, initialFontName="Vera")
    c.setTitle(file.replace('.pdf',''))
    return c
def label(c,x,y,s,size=9,col=ink,bold=False,align='center'):
    c.setFillColor(HexColor(col))
    c.setFont('VeraBd' if bold else 'Vera',size*.93)
    {'center':c.drawCentredString,'left':c.drawString,'right':c.drawRightString}[align](x,y,str(s))
def rule(c,x,y,r,t,col=line,lw=0.5):
    c.setLineWidth(lw)
    c.setStrokeColor(HexColor(col))
    c.line(x,y,r,t)
def proof():
    c=page('probe.pdf',119)
    for x,a in [(80,'Batch 1'),(170,'Batch 2'),(288,'Eviction order'),(405,'Next test of x')]:
        label(c,x,105,a,9,grey,True)
    rule(c,1,99,451,99)
    c.setDash(2,2)
    rule(c,125,96,125,24,teal,1)
    c.setDash()
    for j,(trace,res,order) in enumerate([('xzzz','Miss','u v x z'),('zzxz','Hit','u v z x')]):
        y=76-37*j
        label(c,9,y-3,('A','B')[j],11,ink,True)
        for n,a in enumerate(trace):
            x=61+(n%2)*38+90*(n//2)
            c.setFillColor(HexColor('#D6EEEA' if a=='x' else mist))
            c.roundRect(x-16,y-11,32,22,2,stroke=0,fill=1)
            label(c,x,y-4,a,12,teal if a=='x' else ink,True)
        for n,a in enumerate(order.split()):
            x=249+26*n
            label(c,x,y-4,a,12,teal if a=='x' else ink,True)
            if n<3:rule(c,x-8,y-8,x+8,y-8,rust,1.5)
        label(c,405,y-3,res,10,teal if j else rust,True)
    rule(c,221,95,221,22)
    rule(c,354,95,354,22)
    label(c,125,7,'Uninspected flag of x',8.5,teal,True)
    label(c,288,7,'First three evicted',8.5,rust,True)
    c.showPage();c.save()
def timing():
    c=page('paired.pdf',188)
    with (here.parent/'monotone'/'maintenance'/'results.csv').open() as f:
        d={(i['trace'],int(i['k']),int(i['E']),i['policy']):i for i in csv.DictReader(f)}
    names=['OLTP','P2','P3','P6','P7','P9','P12']
    for r,(e,k) in enumerate((e,k) for e in (256,4096) for k in (4096,4097,16384)):
        y=148-19*r-(10 if r>=3 else 0)
        if r%3==1:label(c,16,y-3,f'{e:,}',9,ink,True)
        label(c,76,y-3,f'{k:,}',9,grey,align='right')
    label(c,16,175,'E',9,ink,True)
    label(c,76,175,'Frames',9,ink,True,align='right')
    rule(c,0,167,451,167)
    rule(c,0,105,451,105)
    for i,(field,title,col) in enumerate([('sweep_ns','Boundary time',teal),('total_ns','Total time',rust)]):
        def coord(t):return 93+188*i+129*t
        label(c,coord(.6),175,title+' ratio',9,ink,True)
        for x in [0,.25,.5,.75,1,1.25]:
            rule(c,coord(x),24,coord(x),162,ink if x==1 else '#D6E0E3',.85 if x==1 else .5)
            label(c,coord(x),11,'%.2f'%x if x else '0',8,ink if x==1 else grey,x==1)
        for r,(e,k) in enumerate((e,k) for e in (256,4096) for k in (4096,4097,16384)):
            y=148-19*r-(10 if r>=3 else 0)
            a=sorted(int(d[n,k,e,'packed'][field])/int(d[n,k,e,'scan'][field]) for n in names)
            assert max(a)<1.25
            rule(c,coord(min(a)),y,coord(max(a)),y,col,1.1)
            for j,v in enumerate(a):
                if j==3:continue
                c.setFillColor(HexColor('#FFFFFF'))
                c.setStrokeColor(HexColor(col))
                c.setLineWidth(.8)
                c.circle(coord(v),y+[-5,2,5,0,-5,-2,4][j],1.9,stroke=1,fill=1)
            c.setFillColor(HexColor(col))
            c.rect(coord(median(a))-2.4,y-2.4,4.8,4.8,fill=1,stroke=0)
    c.showPage();c.save()
if __name__=='__main__':
    proof()
    timing()
