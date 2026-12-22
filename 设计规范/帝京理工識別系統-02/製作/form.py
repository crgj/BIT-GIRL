"""光電系字標的幾何大寫字與單體幾何記號。1000 UPM，字高 720。"""
from shapely import box,LineString,Polygon,union_all
from shapely.affinity import scale,translate
from relay import tube,rounded
import string
def add(*shapes):return union_all(shapes)
def poly(*p):return Polygon(p)
def line(*p,w=84):return LineString(p).buffer(w/2,cap_style='flat',join_style='mitre')
def h(y,x=0,end=600,t=85):return box(x,y,end,y+t)
def v(x,start=0,end=720,t=88):return box(x,start,x+t,end)
def cut(g,r=742):return g.intersection(box(0,0,r,720))
def move(g,x=0,y=0):return translate(g,x,y)
def T(w=600):return add(h(0,0,w),v(w/2-44))
def V(w=680):
    return cut(add(line((37,-20),(w/2-12,719),w=93),line((w-37,-20),(w/2+12,719),w=93),box(w/2-69,637,w/2+69,720)))
def oval(w=680,b=720,t=86):
    el=lambda wid,hei:scale(rounded(0,0,b,b,b/2),wid/b,hei/b,origin='center')
    return move(el(w,b)-el(w-2*t,b-2*t),-(b-w)/2)
def dbowl(w=650,b=720,r=332,t=86):
    return add(v(0,0,b,t),h(0,0,w-r+12,t),h(b-t,0,w-r+12,t),tube(w=w,h=b,r=r,t=t).intersection(box(w-r-2,0,w+1,b)))
def notch(g):return g-box(-2,100,111,620)
def capitals():
    D=dbowl()
    B=add(dbowl(542,392,181,83),move(dbowl(578,411,195,83),0,309))
    E=add(h(0,0,535),h(318,0,501),h(635,0,535))
    F=add(h(0,0,543),h(318,0,461),v(0))
    A=add(scale(V(),1,-1,origin='center'),h(432,145,535,81))
    O=oval(694)
    C=O-box(515,222,717,494)
    G=add(O-box(493,222,709,382),h(335,353,690,79))
    I=v(0)
    H=add(v(0),v(509),h(317,0,540))
    J=add(v(432,0,443),tube(w=520,h=720,r=260,t=88).intersection(box(-2,437,521,720)))
    K=add(v(0),cut(line((57,447),(554,-33),w=91)),cut(line((244,265),(577,756),w=94)))
    L=add(v(0),h(635,0,501))
    M=add(v(0),v(663),cut(line((46,15),(372,557),(706,15),w=84),755),h(0,0,102),h(0,649,751))
    N=add(v(0),v(526),cut(line((42,16),(570,705),w=88)),h(0,0,96),h(635,518,614))
    P=add(dbowl(569,451,220),v(0))
    Q=add(O,line((421,454),(662,715),w=77))
    R=add(P,cut(line((306,396),(556,755),w=91)))
    S=add(tube(w=561,h=402,r=194,t=84).intersection(box(0,0,303,402)),tube(y=318,w=561,h=402,r=201,t=84).intersection(box(263,318,562,720)),h(0,290,525,84),h(636,41,303,84))
    U=add(tube(w=582,r=291,t=88).intersection(box(0,379,582,720)),v(0,0,421),v(494,0,421))
    W=add(V(471),move(V(471),381))
    X=cut(add(line((35,-26),(565,746),w=94),line((565,-26),(35,746),w=94)))
    Y=add(v(264,373),cut(line((34,-29),(308,418),(589,-29),w=94)))
    Z=add(h(0,0,563),h(635,0,563),cut(line((533,35),(32,678),w=87)))
    return dict(zip(string.ascii_uppercase,[A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T(),U,V(),W,X,Y,Z]))

def monograms():
    # 弓形外圈貫穿四個記號，改變內側的接點位置。
    D=add(h(0,0,402,99),h(620,0,402,100),tube(w=740,h=720,r=360,t=100).intersection(box(366,0,740,722)),h(310,0,396,100))
    SOE=add(oval(720,720,93),box(312,222,408,498))
    LAB=add(tube(w=740,h=720,r=357,t=100).intersection(box(0,0,740,348)),v(0,343,636,100),v(640,343,636,100),
            h(620,0,740,100),v(320,330,690,100))
    HI=add(h(0,0,740,98),h(622,0,740,98),v(189,60,663,98),v(453,60,663,98))
    return [D,SOE,LAB,HI]

def dit():
    return add(monograms()[0],v(859,0,720,100),h(0,1076,1756,99),v(1366,86,720,100))
