"""正交漢字母版與英數。漢字 1440×1300，拉丁大寫高 720，座標向下。"""
import hashlib, string
from shapely import box, LineString, union_all
from shapely.affinity import translate,scale
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from base import ROOT, static, TARGET
master=ROOT/'製作/master_v13.py'
if hashlib.sha256(master.read_bytes()).hexdigest()!='63c3a982622c73e54bdf18b1259c651a507103ebdd31cedc2c16bf228a66f5fc':
    raise ValueError('v1.3 母版與封存雜湊不符')
from master_v13 import DISPLAY, contours

def union(*a):
    return union_all(a).simplify(0)
def h(y,l=0,r=1440,t=108):
    return box(l,y,r,y+t)
def v(x,t=0,b=1300,w=126):
    return box(x,t,x+w,b)
def frame(x,y,r,b,t=96):
    return box(x,y,r,b).difference(box(x+t,y+t,r-t,b-t))

def han():
    d={c:scale(g,100,100,origin=(0,0)) for c,g in DISPLAY.glyphs.items()}
    d['重']=union(h(0,110,1330),h(204),frame(90,402,1350,908,102),
                  h(604,100,1340,102),h(998,90,1350),h(1190,t=110),v(653,w=134))
    roof=union(h(0,548,892),h(165),v(0,165,437),v(1314,165,437))
    d['室']=union(roof,h(367,207,1233,104),v(313,398,703),h(605,191,1249),
                  v(1060,526,713),v(650,700,1300,140),h(887,100,1340,116),h(1165,t=135))
    d['實']=union(roof,frame(242,329,1198,612,65),v(663,329,612,105),
                  h(438,0,1440,65),frame(118,675,1322,1158,88),h(810,128,1312,78),
                  h(944,128,1312,78),v(279,1134,1300),v(1035,1134,1300),
                  h(1202,0,405,98),h(1202,1035,1440,98))
    # 馬與僉。兩個口各自封閉，下面兩組人以分岔的直角接點表現。
    ma=union(v(0,0,850,106),v(250,0,846,95),*(h(y,0,545,100) for y in (0,248,496,744)),
             v(444,744,1300,101),h(1200,331,545,100),*(v(x,951,1300 if x==0 else 1145,82) for x in (0,147,294)))
    jian=union(h(0,784,1268,100),v(784,0,221,108),v(1160,0,221,108),
               h(130,612,880,92),h(130,1172,1440,92),h(315,625,1427,101),
               frame(623,511,984,877,90),frame(1078,511,1439,877,90))
    def twin(x):
        return union(v(x+129,937,1117,113),h(1063,x,x+371,92),v(x,1063,1300,100),v(x+271,1063,1300,100))
    d['驗']=union(ma,jian,twin(612),twin(1069))
    return d

def l(*points,t=104):
    return LineString(points).buffer(t/2,cap_style='flat',join_style='mitre',mitre_limit=2)

def latin():
    # 字寬扣除左右邊界。矩形內白、直切端點、水平橫檔。
    def H(y,x=0,r=600,t=99): return h(y,x,r,t)
    def V(x,y=0,b=720,w=108): return v(x,y,b,w)
    def R(x=0,y=0,r=600,b=720,t=103): return frame(x,y,r,b,t)
    cross=H(310)
    C=R()-box(473,189,700,531)
    A=union(V(0),V(492),H(0),H(354))
    B=union(R(0,0,541,401,100),R(0,302,600,720,100))-union(box(473,0,600,61),box(538,658,610,720),box(499,264,610,342))
    D=R()-union(box(538,0,600,62),box(538,658,600,720))
    E=union(V(0),H(0),H(310,0,499),H(621))
    F=union(V(0),H(0),H(320,0,500))
    I=union(H(0,0,336),V(114),H(621,0,336))
    J=union(V(422),H(0,162,530),H(621,0,529),V(0,470))
    K=union(V(0),H(312,0,302),l((249,367),(567,-23)),l((254,346),(583,749)))
    L=union(V(0),H(621,0,530))
    M=union(V(0),V(652),H(0,0,179),H(0,581,760),l((130,25),(380,453),(630,25)))
    N=union(V(0),V(518),l((71,30),(555,690),t=109),H(0,0,118),H(621,508,626))
    P=union(V(0),R(0,0,591,430))
    S=union(H(0),V(0,0,402),H(306),V(492,310),H(621))
    T=union(H(0),V(246))
    U=union(V(0),V(492),H(621))
    def wedge(w=648): return union(l((47,-14),(w/2-20,698)),l((w-47,-14),(w/2+20,698)),H(612,w/2-84,w/2+84,108))
    W=union(wedge(536),translate(wedge(536),400,0))
    X=union(l((44,-26),(566,746)),l((566,-26),(44,746)))
    Y=union(l((42,-27),(303,400),(564,-27)),V(249,358))
    Z=union(H(0),H(621),l((548,62),(52,658)))
    caps=[A,B,C,D,E,F,union(C,H(328,300,600),V(492,369)),union(V(0),cross,V(492)),I,J,K,L,M,N,R(),P,union(R(),V(346,495,786,99)),union(P,l((326,371),(564,753))),S,T,U,wedge(),W,X,Y,Z]
    d={c:g.intersection(box(-60,0,1000,786 if c=='Q' else 720)) for c,g in zip(string.ascii_uppercase,caps)}
    # 小寫共用 x 高，b d p q 在同一肩線上延伸。
    def small(c):
        return translate(scale(d[c],.82,.735,origin=(0,0)),0,191)
    bowl=R(0,191,488,720,96)
    n=union(V(0,191,720,98),H(191,0,488,95),V(390,191,720,98))
    lowers=[
        union(H(191,42,479,91),V(381,191,720,98),R(0,395,479,720,91)),
        union(bowl,V(0,0,520,96)),bowl-box(383,338,503,572),union(bowl,V(392,0,520,96)),
        union(bowl-box(370,506,511,624),H(405,0,482,89)),
        union(V(98,0,720,98),H(0,98,366,94),H(191,0,336,94)),
        union(bowl,V(392,191,910,96),H(816,28,488,94)),union(n,V(0,0,444,98)),
        union(V(0,191,720,101),V(0,0,105,101)),
        union(V(137,191,910,101),V(137,0,105,101),H(816,0,235,94)),
        union(small('K'),V(0,0,500,90)),union(V(0,0,720,99),H(626,0,218,94)),
        union(n,translate(n,390,0)),n,bowl,union(bowl,V(0,350,910,96)),union(bowl,V(392,350,910,96)),
        union(H(191,0,365,94),V(0,191,720,98),V(267,191,366,98)),small('S'),
        union(V(68,26,720,98),H(191,0,355,94),H(626,68,355,94)),bowl-box(96,170,392,350),
        small('V'),small('W'),small('X'),union(bowl-box(96,150,392,360),V(392,380,910,96),H(816,0,488,94)),small('Z')]
    d.update(zip(string.ascii_lowercase,lowers))
    nums=[union(R(),box(241,302,359,418)),union(H(0,80,348),V(240),H(621,40,560)),
          union(H(0),V(492,0,400),cross,V(0,310),H(621)),union(H(0),H(310,102),H(621),V(492)),
          union(V(0,0,481),H(382),V(386)),union(H(0,0,562),V(0,0,362),H(263),V(492,263),H(621),V(0,515)),union(R(0,286,600,720),V(0),H(0)),
          union(H(0),l((549,53),(264,749)).intersection(box(0,0,600,720)),V(490,0,101)),
          union(R(),cross),union(R(0,0,600,432),V(492),H(621))]
    d.update(zip(string.digits,nums))
    return d

def punctuation():
    # 端點採直切，英文括弧各自向外退一階。
    def mirror(g):
        return scale(g,-1,1,origin='center')
    dot=box(0,600,118,720)
    comma=union(dot,box(40,703,118,807),box(-12,774,118,838))
    high=box(0,191,118,311)
    slash=l((25,788),(387,-60),t=88).intersection(box(-70,-40,450,760))
    dash=box(0,373,365,461)
    plus=union(box(0,340,520,430),box(215,125,305,645))
    bracket=union(box(0,-30,98,769),box(0,-30,260,59),box(0,680,260,769))
    paren=union(box(0,70,95,667),box(75,-30,244,95),box(75,642,244,769))
    brace=union(translate(bracket,95,0),box(0,326,110,414))
    angle=l((430,107),(61,360),(430,614),t=92)
    tick=box(0,0,90,232)
    signs={
        '!':union(dot,box(5,0,113,496)),'"':union(tick,translate(tick,193,0)),
        '#':union(box(135,0,217,720),box(403,0,485,720),box(0,184,620,266),box(0,454,620,536)),
        '$':union(latin()['S'],box(255,-69,345,789)),
        '%':union(frame(0,0,251,272,75),frame(410,448,661,720,75),l((93,727),(566,-7),t=73)),
        '&':union(frame(0,268,517,720,92),frame(0,0,440,354,88),l((178,313),(608,703),t=89))-box(273,227,450,364),
        "'":tick,'(':paren,')':mirror(paren),
        '*':union(box(155,18,237,432),l((25,128),(367,322),t=76),l((25,322),(367,128),t=76)),
        '+':plus,',':comma,'-':dash,'.':dot,'/':slash,':':union(dot,high),';':union(comma,high),
        '<':angle,'=':union(box(0,218,518,307),box(0,453,518,542)),'>':mirror(angle),
        '?':union(box(0,0,518,100),box(415,0,518,381),box(199,284,518,381),box(199,284,305,496),translate(dot,193,0),box(0,0,103,188)),
        '@':union(frame(0,0,750,720,89)-box(546,526,752,721),frame(194,177,556,529,85),box(477,437,734,529)),
        '[':bracket,'\\':mirror(slash),']':mirror(bracket),'^':l((28,337),(259,52),(490,337),t=89),
        '_':box(0,757,543,848),chr(96):l((20,-27),(171,131),t=77),'{':brace,'|':box(0,-70,90,808),'}':mirror(brace),
        '~':l((16,430),(141,306),(409,421),(534,297),t=87)
    }
    assert set(signs)==set(string.punctuation)
    return signs

def make():
    f=TTFont(static(),recalcTimestamp=False)
    cmap=f.getBestCmap()
    def insert(c,shape,adv,x,y,s):
        pen=TTGlyphPen(None)
        for ring in contours(shape):
            pts=[(round(x+a*s),round(y-b*s)) for a,b in ring]
            pen.moveTo(pts[0])
            for p in pts[1:]: pen.lineTo(p)
            pen.closePath()
        name=cmap.get(ord(c))
        if name is None:
            name='uni%04X'%ord(c)
            f['vmtx'][name]=(1000,40)
            for table in f['cmap'].tables:
                if table.isUnicode() and table.format in (4,12):
                    table.cmap[ord(c)]=name
        glyph=pen.glyph()
        glyph.recalcBounds(f['glyf'])
        f['glyf'][name]=glyph
        f['hmtx'][name]=(adv,glyph.xMin)
    for c,g in han().items(): insert(c,g,1078,35,835,.7)
    for c,g in latin().items():
        lo,_,hi,_=g.bounds
        side=55 if c in 'lij' else 40
        adv=680 if c.isdigit() else round(hi-lo)+2*side
        insert(c,g,adv,(adv-hi-lo)/2,720,1)
    for c,g in punctuation().items():
        lo,_,hi,_=g.bounds
        insert(c,g,round(hi-lo)+120,60-lo,720,1)
    for c,g in {'‾':box(0,0,1000,64),'ˍ':box(175,810,825,878),
                '∼':l((115,460),(304,338),(696,452),(885,330),t=68),
                '≒':union(h(314,100,900,65),h(509,100,900,65),box(177,141,280,244),box(720,643,823,746))}.items():
        insert(c,g,1000,0,830,1)
    for tag in ('GPOS','GDEF','GSUB','STAT','DSIG'):
        if tag in f: del f[tag]
    family='Dijing Display TC'
    full=family+' SemiBold'
    cn='帝京標題體'
    ps='DijingDisplayTC-SemiBold'
    # 保留原作權利聲明、來源、OFL 授權與連結。重設衍生字型名稱。
    names=f['name']
    names.names=[n for n in names.names if n.nameID in (0,13,14)]
    for i,entry in {1:full,2:'Regular',3:'1.000;DJIT;'+ps,4:full,5:'Version 1.000',6:ps,16:family,17:'SemiBold',
        10:'Original Dijing lettering with a static Traditional Chinese base derived from Noto Sans TC (560). Horizontal display use.'}.items():
        names.setName(entry,i,3,1,0x409)
    for i,entry in {1:cn+' 中黑',2:'Regular',4:cn+' 中黑',16:cn,17:'中黑'}.items():names.setName(entry,i,3,1,0x404)
    os=f['OS/2']
    os.usWeightClass,os.sCapHeight,os.sxHeight=600,720,529
    os.achVendID='DJIT'
    f['head'].fontRevision=1.0
    f['hmtx'][cmap[32]]=(326,0)
    f.save(TARGET)
    print(TARGET.name,TARGET.stat().st_size)
if __name__=='__main__': make()
