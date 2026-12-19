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
for name,path in [('Body',d/'STIXGeneral.ttf'),('Bold',d/'STIXGeneralBol.ttf'),('Sans',p/'IBMPlexSans_400Regular.ttf'),('Strong',p/'IBMPlexSans_700Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(path)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
ink='#14283c'; teal='#006D68'; gray='#4d6374'; line='#c6d5d9'; pale='#e7f5f2'
W,H=612,792
L=50
B=W-2*L
c=Canvas('fifo_bound.pdf',pagesize=(W,H))
c.setTitle("The exact cost of enlarging a FIFO cache")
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
def scan():
    global y
    y-=4
    wid=33
    for j,s in enumerate(['Page','4 entries','5 entries']):
        label(L,y-11-17*j,s,'Strong',9,ink)
    for i in range(12):
        x=L+94+i*wid+(10 if i>=6 else 0)
        label(x+wid/2,y-11,str(i%6),'Strong',10,ink,'mid')
        for j in (1,2):
            miss=j==2 or i in [0,2,4,7,9,11]
            rect(x+1,y-15-17*j,wid-2,15,teal if miss else pale)
            label(x+wid/2,y-11-17*j,'miss' if miss else 'hit','Strong' if miss else 'Sans',8.5,'#ffffff' if miss else teal,'mid')
    y-=58
def table():
    global y
    cols=[0,104,214,350,424,512]
    rows=[['Entries','Calls / period','Front misses','Factor','ns / call'],['255 → 256','32,896','257 → 32,896','128×','170 → 751'],['250 → 256','9,252','257 → 9,252','36×','175 → 772'],['249 → 255','9,216','256 → 9,216','36×','179 → 727']]
    for i,row in enumerate(rows):
        if i==0:rect(L,y-17,B,17,ink)
        if i==1:rect(L,y-17,B,17,pale)
        for j,s in enumerate(row):
            label(L+cols[j]+8 if not j else L+cols[j+1]-9,y-12,s,'Strong' if not i or j==3 else 'Sans',9.3,'#ffffff' if not i else teal if j==3 else ink,'right' if j else 'left')
        y-=17
        bar(L,y,L+B,y)
    y-=9
refs=[
('L. A. Belady, R. A. Nelson & G. S. Shedler (1969). An anomaly in space-time characteristics… CACM 12, 349–353.','https://research.ibm.com/publications/an-anomaly-in-space-time-characteristics-of-certain-programs-running-in-a-paging-machine'),
('P. Fornai & A. Iványi (2010). FIFO anomaly is unbounded. Acta Univ. Sapientiae, Informatica 2, 80–89, §5.','https://arxiv.org/pdf/1003.1336#page=7'),
('J. Reineke & D. Grund (2008). Relative competitiveness of cache replacement policies. LCTES.','https://doi.org/10.1145/1384529.1375506'),
('S. Kahlen & J. Reineke (2025). A Unified Framework for Quantitative Cache Analysis. arXiv:2503.16588.','https://arxiv.org/abs/2503.16588'),
('CPython. Lib/re/__init__.py, _compile and _cache2. The experiment ran on the local 3.12.16 implementation.','https://github.com/python/cpython/blob/main/Lib/re/__init__.py'),
('Linux. Bcache documentation and drivers/md/bcache/alloc.c, invalidate_buckets_fifo.','https://kernel.googlesource.com/pub/scm/linux/kernel/git/torvalds/linux/+/8934827db5403eae57d4537114a9ff88b0a8460f/drivers/md/bcache/alloc.c#214')]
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
    name=['Theorem','Periodic construction','Initialization','Experiment'][page-1]
    label(L,754,'ALGORITHMS     /     CACHE REPLACEMENT','Strong',9,teal)
    label(W-L,754,'RESEARCH NOTE     •     17 DEC 2026','Sans',9,gray,'right')
    bar(L,744,W-L,744,teal,1.2)
    y=724
    size,lead,gap=[(12.5,16.1,8),(12.5,16.1,8),(12.5,16.1,9),(11.35,13.65,7)][page-1]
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
            top=(page==1 and s.startswith('$$\\sup'))
            a=formula(s[2:-2].strip(),19 if top else 15.9)
            w,h,dp,_,_=a
            if top:
                rect(L,y-h-21,B,h+21,pale)
                rect(L,y-h-21,2.5,h+21,teal)
                y-=10
            else:y-=3
            paint(a,(W-w)/2,y-(h-dp),teal if top else ink)
            y-=h+(21 if top else 11)
        elif s=='[scan]':scan()
        elif s=='[table]':table()
        elif s=='[references]':references()
        else:
            for sub in s.split('\n'):
                paragraph(sub,size,lead)
    print(page, 'end',y)
    bar(L,46,W-L,46)
    label(L,30,'FIFO     /     '+name,'Strong',9,gray)
    label(W-L,30,f'{page}   /   {len(pages)}','Strong',9,gray,'right')
    c.showPage()
c.save()
