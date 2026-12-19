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
c=Canvas('clock_amplification.pdf',pagesize=(W,H))
c.setTitle("CLOCK miss amplification at two capacities")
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
('Cornell CS 4410 (2021). Finding an anomaly in the CLOCK algorithm with Harmony.','https://www.cs.cornell.edu/courses/cs4410/2021sp/schedule/slides/13.White.pdf'),
('P. Fornai and A. Iványi (2010). FIFO anomaly is unbounded.','https://arxiv.org/abs/1003.1336'),
('Linux v6.18, drivers/md/dm-bufio.c. See lru_insert, lru_reference and lru_evict.','https://github.com/torvalds/linux/blob/v6.18/drivers/md/dm-bufio.c#L109')]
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
    name=['Results','Upper bound','Invariant','Sharpness','The round','Permutation','Startup','Preparation','Verification'][page-1]
    label(L,754,'ALGORITHMS     /     CACHE REPLACEMENT','Strong',9,teal)
    label(W-L,754,'RESEARCH NOTE     •     17 DEC 2026','Sans',9,gray,'right')
    bar(L,744,W-L,744,teal,1.2)
    y=724
    size,lead,gap=[(12.1,15.7,8),(12.3,16,9),(12.8,16.7,10),(12.4,16.1,9),(12.2,16,8),(12.75,17.0,10),(12.1,15.6,8),(12.35,15.8,9),(11.8,14.8,7)][page-1]
    for s in txt.strip().split('\n\n'):
        s=s.strip()
        if s.startswith('# '):
            label(L,y-15,s[2:],'Strong',25,ink)
            c.bookmarkPage(str(page))
            c.addOutlineEntry(name,str(page))
            y-=34
        elif s.startswith('## '):
            y-=3
            label(L,y-10,s[3:],'Strong',14.2,teal)
            y-=20
        elif s.startswith('$$'):
            top=page==1 and r'2r-3' in s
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
Path('clock_amplification.md').write_text(md)
