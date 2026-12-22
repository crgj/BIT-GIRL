from pathlib import Path
from base import ROOT
from fontTools.ttLib import TTFont
from PIL import ImageFont
from string import ascii_letters,digits
import json
def verify_font():
    source=TTFont(ROOT/'字型/DijingDisplayTC-SemiBold.ttf')
    p=ROOT/'字型/DijingRelayTC-SemiBold.ttf'
    t=TTFont(p)
    cm=t.getBestCmap()
    assert t['name'].getDebugName(6)=='DijingRelayTC-SemiBold'
    assert cm==source.getBestCmap() and len(cm)==20749
    f=ImageFont.truetype(str(p),120)
    assert len({f.getlength(c) for c in digits})==1
    assert len({bytes(f.getmask(c)) for c in digits+ascii_letters})==62
    for c in ascii_letters+digits:
        glyph=cm[ord(c)]
        assert t['glyf'][glyph].compile(t['glyf'])!=source['glyf'][glyph].compile(source['glyf']),c
    for c in '帝京理工重實驗室大學光電院':
        g=t['glyf'][cm[ord(c)]]
        assert (g.xMin,g.xMax,g.yMin,g.yMax)==(35,1043,-75,835)
    im=f.getmask('帝')
    seq=[im[(im.size[1]-3)*im.size[0]+x]>128 for x in range(im.size[0])]
    assert sum(b and not a for a,b in zip([False]+seq,seq))==5
    zero=t['glyf'][cm[48]]
    assert 1.01<(zero.xMax-zero.xMin)/(zero.yMax-zero.yMin)<1.16
    print('TTF  |  20,749 碼位，62 個英數字形相異，數字等寬，十三個專屬漢字同字面，帝五豎齊底')
if __name__=='__main__':verify_font()
