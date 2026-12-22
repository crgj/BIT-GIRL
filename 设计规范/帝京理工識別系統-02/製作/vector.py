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
FONTS={'q':TTFont(TARGET),'d':TTFont(ROOT/'字型/DijingRelayTC-SemiBold.ttf'),'b':TTFont(static())}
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


