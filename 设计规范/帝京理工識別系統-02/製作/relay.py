"""帝京機務體。量測提供圖形，重新構造等線字與短幅地標。"""
from base import ROOT,TARGET
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely import box, LineString, Polygon, union_all, get_parts
from shapely.affinity import scale,translate
from shapely.geometry.polygon import orient
from string import ascii_uppercase,ascii_lowercase,digits
import numpy as np
from PIL import Image
import json
FACE=ROOT/'字型/DijingRelayTC-SemiBold.ttf'

def measure():
    im=np.array(Image.open(ROOT/'依據/字形參考.png').convert('L'))
    data=[]
    for cutoff in [150,160,180]:
        ys=np.where((im>cutoff).any(1))[0]
        boxes=[]
        for yy in np.split(ys,np.where(np.diff(ys)>1)[0]+1):
            xx=np.where((im[yy,:]>cutoff).any(0))[0]
            boxes.append([int(i) for i in [xx.min(),yy.min(),xx.max()-xx.min()+1,yy.max()-yy.min()+1]])
        data.append(dict(threshold=cutoff,boxes=boxes))
    (ROOT/'依據/比例量測.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    return data
def merge(*g):return union_all(g).simplify(.55)
def rounded(x,y,w,h,r):
    r=min(r,w/2-.2,h/2-.2)
    return box(x+r,y+r,x+w-r,y+h-r).buffer(r,quad_segs=12)
def tube(x=0,y=0,w=760,h=720,r=222,t=104):
    return rounded(x,y,w,h,r)-rounded(x+t,y+t,w-2*t,h-2*t,max(22,r-t))
def stroke(*ps,t=104):return LineString(ps).buffer(t/2,cap_style='flat',join_style='round')
def V(x,top=0,bottom=720,t=104):return box(x,top,x+t,bottom)
def H(y,left=0,right=760,t=104):return box(left,y,right,y+t)
def shift(g,x,y=0):return translate(g,x,y)
def sized(g,w,h,y=0):
    a,b,c,d=g.bounds
    return shift(scale(shift(g,-a,-b),w/(c-a),h/(d-b),origin=(0,0)),0,y)
def latin():
    # 以膠囊圓弧構造折返的數字，直線段與圓弧等粗。
    A=merge(tube(r=218).intersection(box(0,0,760,432)),V(0,245),V(656,245),H(386,70,681))
    def bowl(w,h,r):
        return merge(tube(w=w,h=h,r=r)-box(-1,-1,r,h+1),H(0,0,r+1),H(h-104,0,r+1),V(0,0,h))
    B=merge(bowl(703,408,189),shift(bowl(747,412,190),0,308))
    O=tube(r=163)
    C=O-box(601,224,780,496)
    D=bowl(756,720,280)
    E=merge(V(0),H(0,0,684),H(307,0,570),H(616,0,684))
    F=E-box(104,530,720,760)
    G=merge(C,H(320,365),V(656,320,507))
    I=merge(V(164),H(0,0,432),H(616,0,432))
    J=merge(tube(w=662).intersection(box(0,460,662,720)),H(0,238,662),V(558,0,504))
    K=merge(V(0),H(298,75,301),stroke((251,350),(654,-39)),stroke((258,322),(671,752)))
    L=merge(V(0),H(616,0,660))
    M=merge(V(0),V(812),stroke((48,24),(458,508),(868,24)),H(0,0,143),H(0,773,916))
    N=merge(V(0),V(651),stroke((61,35),(690,685)),H(0,0,112),H(616,645,755))
    P=bowl(724,465,218).union(V(0))
    Q=merge(O,stroke((465,485),(714,761),t=85))
    R=merge(P,stroke((390,407),(699,754)))
    S=merge(tube(w=728,h=411,r=205).intersection(box(0,0,368,411)),H(0,315,728), H(307,350,430),
        tube(y=307,w=728,h=413,r=206).intersection(box(410,307,729,720)),H(616,0,462))
    T=merge(H(0),V(328))
    U=tube(r=218)-box(104,0,656,265)
    U=merge(U,V(0,0,262),V(656,0,262))
    def wedge(w):
        return merge(stroke((45,-27),(w/2,676),(w-45,-27),t=108),H(626,w/2-65,w/2+65))
    W=merge(wedge(551),shift(wedge(551),425))
    X=merge(stroke((39,-32),(714,752)),stroke((714,-32),(39,752)))
    Y=merge(stroke((39,-32),(377,368),(714,-32)),V(325,340))
    Z=merge(H(0),H(616),stroke((719,54),(41,666)),V(0,578,680),V(656,24,142))
    gs=[A,B,C,D,E,F,G,merge(V(0),V(656),H(308)),I,J,K,L,M,N,O,P,Q,R,S,T,U,wedge(784),W,X,Y,Z]
    d={k:g.intersection(box(-80,0,1080,794 if k=='Q' else 720)) for k,g in zip(ascii_uppercase,gs)}
    def low(key,w=569):return sized(d[key],w,520,200)
    o=tube(0,200,574,520,180,94)
    n=merge((o-box(-5,488,606,750)),V(0,200,720,94),V(480,390,720,94))
    a=merge(H(200,48,388,90),tube(0,398,563,322,160,88),V(469,359,720,94),
            tube(174,200,389,520,179,94).intersection(box(322,199,575,411)))
    lowers=[a,merge(o,V(0,0,720,94)),o-box(470,394,580,520),merge(o,V(480,0,720,94)),
        merge((o-box(468,492,600,587)),H(410,31,562,82)),merge(V(109,0,720,97),H(0,111,415,95),H(200,0,374,94)),
        merge(o,V(480,206,897,94),H(813,58,574,91)),merge(n,V(0,0,720,94)),merge(V(0,200,720,98),V(0,0,102,98)),
        merge(V(131,200,890,98),V(131,0,102,98),H(806,0,229,94)),merge(low('K',509),V(0,0,720,81)),
        merge(V(0,0,720,101),H(626,0,226,94)),sized(merge(n,shift(n,480)),902,520,200),n,o,merge(o,V(0,200,904,94)),
        merge(o,V(480,200,904,94)),n.intersection(box(0,183,376,721)),low('S'),merge(V(66,33,720,94),H(200,0,399,92),H(626,66,410,94)),
        merge((o-box(-1,198,575,435)),V(0,200,500,94),V(480,200,720,94)),low('V'),low('W',794),low('X'),merge(low('Y'),V(239,626,903,90),H(812,31,300,91)),low('Z')]
    d.update(zip(ascii_lowercase,lowers))
    z=tube(r=325)
    one=merge(V(397),Polygon([(177,171),(352,0),(501,0),(501,104),(400,104),(255,244)]))
    two=merge(tube(h=412,r=204).intersection(box(375,0,761,414)),H(0,0,451),H(308,213,489),V(0,528,720),H(616),
              tube(y=308,h=446,r=210).intersection(box(0,308,322,541)))
    three=merge(bowl(729,413,204),shift(bowl(758,413,204),0,307))-box(-10,104,168,616)
    four=merge(V(493),H(420),stroke((302,-22),(49,462)),V(0,438,522))
    five=merge(H(0,0,703),V(0,0,390),H(286,0,346),tube(y=286,h=434,r=216).intersection(box(300,286,760,720)),H(616,0,344))
    six=merge(tube(y=281,h=439,r=215),H(0,217,700),tube(r=220).intersection(box(0,0,272,327)),V(0,235,530))
    seven=merge(H(0),stroke((718,31),(269,757))).intersection(box(0,0,760,720))
    eight=merge(tube(19,0,722,413,201),tube(0,307,760,413,205))
    nine=scale(six,-1,-1,origin='center')
    d.update({k:g.intersection(box(-20,0,800,720)) for k,g in zip(digits,[z,one,two,three,four,five,six,seven,eight,nine])})
    from form import capitals
    d.update(capitals())
    return d

def write_shape(shape,dx=0,top=720):
    pen=TTGlyphPen(None)
    for g in get_parts(shape.simplify(.82)):
        if g.geom_type!='Polygon' or g.area<5:continue
        poly=orient(g,1)
        for ring in [poly.exterior,*poly.interiors]:
            pts=[(round(x+dx),round(top-y)) for x,y in list(ring.coords)[:-1]]
            pen.moveTo(pts[0])
            for p in pts[1:]:pen.lineTo(p)
            pen.closePath()
    return pen.glyph()

def han_curve(g):
    # 每處折角作小量二次曲線過渡，不動筆畫中心與齊底端點。
    pen=TTGlyphPen(None)
    start=0
    for end in g.endPtsOfContours:
        pts=np.array(g.coordinates[start:end+1],dtype=float)
        start=end+1
        pts=pts[np.any(pts!=np.roll(pts,1,axis=0),axis=1)]
        corners=[]
        for j,p in enumerate(pts):
            a=pts[j-1]-p
            b=pts[(j+1)%len(pts)]-p
            r=min(18,np.linalg.norm(a)*.22,np.linalg.norm(b)*.22)
            point=lambda v:tuple(np.round(v).astype(int))
            corners.append((point(p+r*a/np.linalg.norm(a)),point(p),point(p+r*b/np.linalg.norm(b))))
        pen.moveTo(corners[-1][2])
        for t,mid,q in corners:
            pen.lineTo(t);pen.qCurveTo(mid,q)
        pen.closePath()
    return pen.glyph()

def faculty():
    def h(y,x=0,r=1440,t=112):return box(x,y,r,y+t)
    def v(x,y=0,b=1300,w=124):return box(x,y,x+w,b)
    def f(x,y,r,b,t=105):return box(x,y,r,b)-box(x+t,y+t,r-t,b-t)
    da=merge(v(647,0,790,146),h(315,t=132),h(685,284,1156,128),v(284,685,1300,139),
             v(1017,685,1300,139),h(1169,0,423,131),h(1169,1017,1440,131))
    xue=merge(v(110,0,529,116),v(1214,0,529,116),*(h(y,x,x+345,96) for x in [110,985] for y in [0,172,344]),
              v(533,0,434,94),v(813,0,434,94),h(171,530,910,98),
              h(508,t=104),v(0,508,818),v(1316,508,818),
              h(691,249,1190,99),v(1060,691,918),h(846,654,1184,89),v(654,847,1300,135),h(992,t=101),h(1193,365,789,107))
    light=merge(v(650,0,633,140),v(165,76,401,134),v(1141,76,401,134),h(480,t=124),
                v(333,480,1300,140),v(872,480,1300,140),h(1167,0,473,133),h(1167,872,1440,133),v(1304,974,1300,136))
    electric=merge(h(0,68,1372,100),h(168,t=96),v(0,168,493),v(1316,168,493),
        h(361,212,560,91),h(361,880,1228,91),v(655,0,1300,130),f(78,542,1340,1099,105),
        h(771,97,1320,95),h(1197,655,1440,103),v(1325,1155,1300,115))
    yuan=merge(v(0,0,1300,119),h(0,0,392),v(277,0,516,115),h(416,114,393,111),
        v(309,416,1096,111),h(982,180,420,114),h(0,814,1101),h(195,502,1440),v(502,195,493),v(1316,195,493),
        h(411,682,1260),h(646,495,1440,118),v(663,665,1300,128),v(1044,665,1300,128),h(1180,467,791,120),h(1180,1044,1440,120),v(1322,1037,1300,118))
    return dict(zip('大學光電院',[da,xue,light,electric,yuan]))
def build():
    print(measure()[1])
    f=TTFont(TARGET,recalcTimestamp=False)
    cm=f.getBestCmap()
    for c,g in latin().items():
        name=cm[ord(c)]
        x,y,r,b=g.bounds
        adv=842 if c.isdigit() else round(r-x)+94
        glyph=write_shape(g,(adv-x-r)/2)
        glyph.recalcBounds(f['glyf'])
        f['glyf'][name]=glyph
        f['hmtx'][name]=(adv,glyph.xMin)
    for c,g in faculty().items():
        name=cm[ord(c)]
        f['glyf'][name]=write_shape(scale(g,.7,.7,origin=(0,0)),35,835)
        f['hmtx'][name]=(1078,35)
    for c in '帝京理工重實驗室大學光電院':
        name=cm[ord(c)]
        f['glyf'][name]=han_curve(f['glyf'][name])
    names=f['name']
    names.names=[n for n in names.names if n.nameID in (0,13,14)]
    for lang,en in [(0x409,'Dijing Relay TC'),(0x404,'帝京機務體')]:
        weight='SemiBold' if lang==0x409 else '中黑'
        for i,s in {1:en+' '+weight,2:'Regular',4:en+' '+weight,16:en,17:weight}.items():names.setName(s,i,3,1,lang)
    for i,s in {3:'2.000;DJIT;DijingRelayTC-SemiBold',5:'Version 2.000',6:'DijingRelayTC-SemiBold',
        10:'Compact instrument lettering derived from Dijing Display TC and Noto Sans TC. Horizontal use.'}.items():names.setName(s,i,3,1,0x409)
    f['OS/2'].sxHeight=520
    f['head'].fontRevision=2
    f.save(FACE)
if __name__=='__main__':build()
