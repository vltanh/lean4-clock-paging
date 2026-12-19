"""Build a short PDF research note using ReportLab and STIX math."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib as mpl
from matplotlib.mathtext import MathTextParser
from matplotlib.font_manager import FontProperties
mpl.rcParams['mathtext.fontset']='stix'
mp=MathTextParser('path')
d=Path(mpl.get_data_path())/'fonts/ttf'
p=Path('/usr/share/fonts/truetype/artifacts/ibm-plex-sans')
if not p.is_dir():
    p=d
for name,path in [('Body',d/'STIXGeneral.ttf'),('Bold',d/'STIXGeneralBol.ttf'),('Sans',p/'IBMPlexSans_400Regular.ttf' if p!=d else d/'DejaVuSans.ttf'),('Strong',p/'IBMPlexSans_700Bold.ttf' if p!=d else d/'DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(path)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
ink='#14283c'; teal='#006D68'; gray='#4d6374'; line='#c6d5d9'; pale='#e7f5f2'
W,H=612,792
L=50
B=W-2*L
c=Canvas('clock_finite.pdf',pagesize=(W,H))
c.setTitle("Exact finite formulas for CLOCK miss ratios")
c.setAuthor('Algorithm research note')
def label(x,y,s,f='Sans',sz=10,col=gray,al='left'):
    c.setFillColor(HexColor(col)); c.setFont(f,sz)
    {'left':c.drawString,'right':c.drawRightString,'mid':c.drawCentredString}[al](x,y,s)
def bar(x,y,x2,y2,col=line,th=.55):
    c.setStrokeColor(HexColor(col)); c.setLineWidth(th); c.line(x,y,x2,y2)
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col)); c.rect(x,y,w,h,fill=1,stroke=0)
def formula(s,size):
    w,h,depth,gl,rs=mp.parse('$'+s+'$',72,FontProperties(size=size))
    return w,h,depth,gl,rs
def paint(a,x,y,col=ink):
    w,h,dp,gl,rs=a
    for f,sz,ch,dx,dy in gl:
        name=Path(f.fname).stem
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name,f.fname))
        if ch not in pdfmetrics.getFont(name).face.charWidths: print('MISSING',name,ch,chr(ch))
        label(x+dx,y+dy,chr(ch),name,sz,col)
    for dx,dy,ww,hh in rs:
        rect(x+dx,y+dy,ww,hh,col)
def paragraph(s,size,leading):
    global y
    words=[[]]
    def flush():
        global y
        y-=size*.86
        at=L
        for seq in lineitems:
            for kind,w,payload in seq:
                if kind=='math': paint(payload,at,y)
                else: label(at,y,payload,kind,size,ink)
                at+=w
            at+=size*.25
        y-=leading-size*.86
    for j,t in enumerate(s.split('$')):
        if j%2:
            a=formula(t,size*.96)
            words[-1].append(('math',float(a[0]),a))
        else:
            for f,r in enumerate(t.split('**')):
                font='Body' if f%2==0 else 'Bold'
                for k,v in enumerate(r.split(' ')):
                    if k and words[-1]:words.append([])
                    if v:
                        words[-1].append((font,pdfmetrics.stringWidth(v,font,size),v))
    lineitems=[]
    x=0
    for wseq in words:
        wid=sum(t[1] for t in wseq)
        if x+wid>B and lineitems:
            flush()
            lineitems=[]
            x=0
        lineitems.append(wseq)
        x+=wid+size*.25
    if lineitems: flush()
    y-=gap
refs=[
('E. Lawler (1972). Optimal cycles in graphs.','https://digicoll.lib.berkeley.edu/nanna/record/134261/files/ERL-m-343.pdf?registerDownload=1&version=1&withWatermark=0'),
('R. Karp (1977). A characterization of the minimum cycle mean in a digraph.','https://www2.eecs.berkeley.edu/Pubs/TechRpts/1977/Archive/ERL-m-77-47.pdf'),
('G. Merlet, T. Nowak and S. Sergeev (2013). Weak CSR expansions and transience bounds in max-plus algebra.','https://arxiv.org/abs/1310.2475')]
data=[['Pair','Ratio','All states','Retained states','(t, p, g)'],
['2 to 3','3/2','103','51','(2, 2, 3)'],
['3 to 4','2','2,177','904','(4, 2, 4)'],
['4 to 5','5/2','48,477','19,317','(14, 2, 5)'],
['5 to 6','9/2','1,253,517','489,716','(10, 2, 9)'],
['6 to 7','31/6','37,090,034','14,324,811','(17, 6, 31)']]
def models():
    global y
    for n,row in enumerate(data):
        y-=19
        if n==0:rect(L,y,B,19,teal)
        elif n%2:rect(L,y,B,19,pale)
        for j,s in enumerate(row):
            label(L+[10,111,244,381,498][j],y+5,s,'Strong' if n==0 or j==1 else 'Sans',10.6,'#ffffff' if n==0 else ink,'left' if not j else 'right')
    y-=11
def references():
    global y
    y-=4
    bar(L,y,L+B,y)
    y-=13
    label(L,y,'SOURCES    /    Linked references','Strong',8.5,teal)
    for j,(s,url) in enumerate(refs):
        y-=11.2
        label(L,y,'['+str(j+1)+']','Strong',8.3,teal)
        label(L+18,y,s,'Sans',8.35,gray)
        c.linkURL(url,(L,y-2,L+B,y+8),relative=0,thickness=0)
    y-=6
pages=Path('note.in').read_text().strip().split('\n---\n')
for page,txt in enumerate(pages,1):
    name=['Results','State space','Small hits','Cycle formula','All budgets','First excess','Second budget','Joint misses','Attainment','Six to seven','Recurrences','Evidence'][page-1]
    label(L,754,'ALGORITHMS     /     CACHE REPLACEMENT','Strong',9,teal)
    label(W-L,754,'RESEARCH NOTE     •     17 DEC 2026','Sans',9,gray,'right')
    bar(L,744,W-L,744,teal,1.2)
    y=724
    size,lead,gap=[(12.6,16.1,9),(12.7,16.5,9),(12.7,16.4,9),(13.1,17.3,10),(12.9,16.9,10),(12.9,16.9,10),(12.6,16.1,9),(13.2,17.6,11),(13.1,17.3,10),(12.7,16.5,9),(12.9,16.9,9),(12.2,15.5,8)][page-1]
    for s in txt.strip().split('\n\n'):
        s=s.strip()
        if s.startswith('# '):
            label(L,y-15,s[2:],'Strong',min(25,B/pdfmetrics.stringWidth(s[2:],'Strong',1)),ink)
            c.bookmarkPage(str(page))
            c.addOutlineEntry(name,str(page))
            y-=34
        elif s.startswith('## '):
            y-=3
            label(L,y-10,s[3:],'Strong',14.2,teal)
            y-=20
        elif s.startswith('$$'):
            top=page==1 and 'A(m,M)' in s and 'otimes' in s
            a=formula(s[2:-2].strip(),19 if top else 15.9)
            w,h,dp,_,_=a
            assert w<=B
            if top:
                rect(L,y-h-21,B,h+21,pale)
                rect(L,y-h-21,2.5,h+21,teal)
                y-=10
            else:y-=3
            paint(a,(W-w)/2,y-(h-dp),teal if top else ink)
            y-=h+(21 if top else 11)


        elif s=='[models]':models()
        elif s=='[references]':references()
        else:
            for sub in s.split('\n'):
                paragraph(sub,size,lead)
    print(page, 'end',y)
    bar(L,46,W-L,46)
    label(L,30,'CLOCK     /     '+name,'Strong',9,gray)
    label(W-L,30,f'{page}   /   {len(pages)}','Strong',9,gray,'right')
    c.showPage()
c.save()
md=Path('note.in').read_text().replace('[references]', chr(10).join(f'{j}. [{title}]({url})' for j,(title,url) in enumerate(refs,1)))
md=md.replace('[models]',chr(10).join('| '+' | '.join(row)+' |' for row in [data[0],['---']*5]+data[1:]))
Path('clock_finite.md').write_text(md)
