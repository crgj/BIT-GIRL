"""共用向量排版引擎。PDF 使用內嵌子集，SVG 所有文字轉曲。"""
from pathlib import Path
from functools import lru_cache
from html import escape
from math import cos,sin,pi
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as PDFont
from base import ROOT, TARGET, static

K='#101416'
P='#F0EFE7'
R='#FF502D'
C='#80E3DD'
Y='#FFBD36'
M='#A8B4B5'
G='#374246'
SL='#1B2326'
DK='#526164'
LT='#C9CFCA'
RED='#A22214'
FONTS={'d':TTFont(TARGET),'b':TTFont(static())}
GLYPHS={k:f.getGlyphSet() for k,f in FONTS.items()}
CMAP={k:f.getBestCmap() for k,f in FONTS.items()}
for n,f in FONTS.items():
    pdfmetrics.registerFont(PDFont(n,f.reader.file.name))
def metrics(c,font):
    gid=CMAP[font][ord(c)]
    return FONTS[font]['hmtx'][gid][0]/1000
def width(s,size=1,font='d',tr=0):
    return sum(metrics(c,font)*size for c in s) + tr*max(0,len(s)-1)
@lru_cache(None)
def glyph(c,font):
    pen=SVGPathPen(GLYPHS[font])
    GLYPHS[font][CMAP[font][ord(c)]].draw(pen)
    return pen.getCommands()
def fmt(n):return ('%.5f'%n).rstrip('0').rstrip('.') or '0'

class Draw:
    def __init__(self,w,h,bg=None,cv=None):
        self.w,self.H=w,h
        self.cv=cv
        self.svg=[]
        if bg:self.rect(0,0,w,h,bg)
    def rect(self,x,y,w,h,color=K,stroke=0):
        assert w>=0 and h>=0,(x,y,w,h)
        if self.cv:
            if stroke:
                self.cv.setStrokeColor(HexColor(color))
                self.cv.setLineWidth(stroke)
            else:self.cv.setFillColor(HexColor(color))
            self.cv.rect(x,self.H-y-h,w,h,stroke=int(bool(stroke)),fill=int(not stroke))
        else:
            paint=f'fill="none" stroke="{color}" stroke-width="{stroke}"' if stroke else f'fill="{color}"'
            self.svg.append(f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" {paint}/>')
    def line(self,pts,col=K,weight=1,fill=False):
        if self.cv:
            p=self.cv.beginPath()
            for i,(x,y) in enumerate(pts):
                (p.lineTo if i else p.moveTo)(x,self.H-y)
            self.cv.setStrokeColor(HexColor(col));self.cv.setLineWidth(weight)
            self.cv.setFillColor(HexColor(col))
            if fill:p.close()
            self.cv.drawPath(p,stroke=int(not fill),fill=int(fill))
        else:
            d='M'+'L'.join(f'{fmt(x)} {fmt(y)}' for x,y in pts)
            paint=f'fill="{col}"' if fill else f'fill="none" stroke="{col}" stroke-width="{fmt(weight)}"'
            self.svg.append(f'<path d="{d}" {paint}/>')
    def ring(self,x,y,r,col=K,w=1):
        if self.cv:
            self.cv.setLineWidth(w)
            self.cv.setStrokeColor(HexColor(col))
            self.cv.circle(x,self.H-y,r,stroke=1,fill=0)
        else:self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}"/>')
    def text(self,x,y,s,z,col=K,font='d',tr=0,align='l',fit=None):
        # y 為基線。fit 僅按比例縮小，不拉伸。
        if fit and width(s,z,font,tr)>fit:z=(fit-tr*(len(s)-1))/width(s,1,font)
        assert z>0
        w=width(s,z,font,tr)
        if align=='r':x-=w
        if align=='c':x-=w/2
        if self.cv:
            t=self.cv.beginText(x,self.H-y)
            t.setFont(font,z)
            t.setFillColor(HexColor(col))
            t.setCharSpace(tr)
            t.textOut(s)
            t.setCharSpace(0)
            self.cv.drawText(t)
        else:
            self.svg.append(f'<g fill="{col}" aria-label="{escape(s)}">')
            for c in s:
                if not c.isspace():self.svg.append(f'<path transform="translate({fmt(x)} {fmt(y)}) scale({fmt(z/1000)} {fmt(-z/1000)})" d="{glyph(c,font)}"/>')
                x+=z*metrics(c,font)+tr
            self.svg.append('</g>')
        return w
    def b(self,x,y,s,z=15,col=K,**kw):return self.text(x,y,s,z,col,'b',**kw)
    def save(self,file,title):
        path=ROOT/file
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.H}" viewBox="0 0 {self.w} {self.H}" role="img">\n<title>{escape(title)}</title>\n'+'\n'.join(self.svg)+'\n</svg>\n',encoding='utf-8')

NAMES=[('帝京理工','DIJING INSTITUTE OF TECHNOLOGY','DJIT',R),('帝京實驗室','DIJING LABORATORIES','DJL',C),('帝京重工','DIJING HEAVY INDUSTRIES','DHI',Y)]
# 24×24。共通的冠頂與左右肩，門柱、試管及工字鋼各自填入下方。
HEAD=[(0,3,8,3),(10,0,4,6),(16,3,8,3)]
MARKS=[[(0,8,24,3),(0,11,3,13),(21,11,3,13),(5,13,3,11),(16,13,3,11),(10,11,4,13)],
       [(0,8,8,3),(16,8,8,3),(5,11,3,13),(16,11,3,13),(8,21,8,3),(10,8,4,10),(0,13,3,6),(21,13,3,6)],
       [(0,8,24,4),(0,12,4,6),(20,12,4,6),(9,12,6,8),(0,20,24,4)]]
def mark(a,x,y,z,n=0,col=K):
    u=z/24
    for i,j,w,h in HEAD+MARKS[n]:
        a.rect(x+i*u,y+j*u,w*u,h*u,col)
def signature(a,x,y,z,n=0,ink=K,spot=None):
    zh,en,_,accent=NAMES[n]
    mark(a,x,y,z,n,spot or ink)
    x+=z*1.25
    fs=.762*z
    a.text(x-.035*fs,y+.695*z,zh,fs,ink)
    w=width(zh,fs)-.07*fs
    sz=min(.146*z,w/width(en))
    a.text(x,y+.984*z,en,sz,ink,tr=(w-width(en,sz))/(len(en)-1))
def target(a,x,y,r,col=C,low=G,detail=True):
    def polar(t,d):return (x+r*d*cos(t),y+r*d*sin(t))
    for radius,stroke,tint in [(1,.004,low),(.886,.008,col),(.725,.003,low),(.616,.007,low),(.454,.003,col),(.374,.028,low),(.262,.004,col)]:
        a.ring(x,y,r*radius,tint,r*stroke)
    for i in range(120):
        t=pi*i/60
        a.line([polar(t,.903),polar(t,.992 if i%10==0 else (.968 if i%5==0 else .94))],col if i%5==0 else low,r*(.01 if i%10==0 else .005))
    for i in range(24):
        t=pi*i/12
        def sector(d0,d1,arc,ink):
            pts=[polar(t+j*arc/5,d0) for j in range(-5,6)]+[polar(t+j*arc/5,d1) for j in range(5,-6,-1)]
            a.line(pts,ink,fill=True)
        sector(.755,.841,.105,col if i in (0,1,2,3,21,22,23) else low)
        if i%3==0:
            sector(.477,.594,.161,low)
            a.line([polar(t,.649),polar(t,.746)],col,r*.023)
            a.ring(*polar(t,.533),r*.024,col,.005*r)
        if detail and i%3!=0:
            a.line([polar(t,.497),polar(t,.678)],low,.006*r)
            for d in (.32,.665):
                a.line([polar(t-.082,d),polar(t+.082,d)],col,r*.006)
    for j in range(4):
        t=pi*j/2
        a.line([polar(t,1.025),polar(t,1.12)],col,.017*r)
        a.line([polar(t,.184),polar(t,.317)],col,.009*r)
    a.rect(x-r*.055,y-r*.055,.11*r,.11*r,col)
