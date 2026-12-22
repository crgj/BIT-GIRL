"""Build two transparent vector marks from the DIT master paths and Dijing Relay outlines.
Run from the project with Python 3 + fontTools. This does not alter the film stills.
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
import re
dst=Path(__file__).resolve().parent
src=dst.parents[1]/'设计规范'/'帝京理工-03-材質與細節'
font=TTFont(src/'字型'/'DijingRelayTC-SemiBold.ttf')
gs=font.getGlyphSet()
code='BL-01'
def label(width,center,baseline,ink):
    out=[]
    pos=0
    for ch in code:
        name=font.getBestCmap()[ord(ch)]
        pen=SVGPathPen(gs)
        gs[name].draw(pen)
        out.append(f'<path transform="translate({pos} 0)" d="{pen.getCommands()}"/>')
        pos+=font["hmtx"][name][0]+46
    s=width/(pos-46)
    return f'<g fill="{ink}" transform="translate({center-width/2:.3f} {baseline}) scale({s:.8f} {-s:.8f})">' + ''.join(out)+'</g>'
def icon(name,x,y,w):
    data=(src/'校徽'/f'圖形-{name}.svg').read_text(encoding="utf8")
    paths=re.findall(r'<path [^>]+/>',data)
    assert len(paths)==5
    return f'<g transform="translate({x} {y}) scale({w/760:.8f})">' + ''.join(paths)+'</g>'
def write(name,w,h,items):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w/20}mm" height="{h/20}mm"><title>白翎 {code} · {name}</title>'+items+'</svg>'
    (dst/f'{name}_{code}.svg').write_text(svg,encoding='utf8')
    return svg
a=write('头侧_墨色',320,240,icon('墨色',50,15,220)+label(240,160,222,'#0C1015'))
b=write('肩部_反白',890,194,icon('反白',25,23,238)+'<path stroke="#FBFCFD" stroke-width="3" d="M315 25V169"/>'+label(465,595,144,'#FBFCFD'))
preview='<!DOCTYPE html><meta charset="utf-8"><title>BL-01</title><style>body{margin:0}div{display:grid;place-items:center;height:330px;background:#edf0f1}div+div{background:#151b21}svg{width:auto;height:200px}div+div svg{height:148px}</style><div>'+a+'</div><div>'+b+'</div>'
(dst/'标识试排.html').write_text(preview,encoding='utf8')
