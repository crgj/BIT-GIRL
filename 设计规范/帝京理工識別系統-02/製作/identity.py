"""帝京理工單位識別。只輸出自製標誌，現實校徽僅放在研究頁。"""
from vector import *
from assets import icon,ICONS
from relay import rounded,tube
from shapely import union_all,Point
def merge(*items):return union_all(items)
from shapely import box,Polygon,get_parts
from shapely.affinity import scale
from shapely.geometry.polygon import orient
from math import radians
import subprocess
PAPER='#EDF0F1'; BLACK='#0C1015'; WHITE='#FBFCFD'; ICE='#B7C6D4'
STEEL='#202B37'; METAL='#7C8B98'; LOW='#475867'; LINE='#C0C9CD'; GOLD='#F4B84F'
from crest import official,emblem,BLUE,FROST
UNITS=[
 ('帝京理工','DIJING INSTITUTE OF TECHNOLOGY','DIT'),
 ('光電學院','SCHOOL OF OPTOELECTRONICS','SOE'),
 ('光電實驗室','ELECTRO-OPTICS LAB','L07'),
 ('帝京重工','DIJING HEAVY INDUSTRIES','DHI')]
def shape(a,g,x,y,s,ink):
    # 非零環繞使鏤空在透明底仍然正確。
    d=a.cv.beginPath() if a.cv else []
    for poly in get_parts(g.simplify(.025)):
        if poly.geom_type!='Polygon':continue
        poly=orient(poly,1)
        for ring in (poly.exterior,*poly.interiors):
            pts=[(x+i*s,y+j*s) for i,j in list(ring.coords)[:-1]]
            if a.cv:
                for k,(u,v) in enumerate(pts):(d.lineTo if k else d.moveTo)(u,a.H-v)
                d.close()
            else:d.append('M'+'L'.join(f'{u:.3f} {v:.3f}' for u,v in pts)+'Z')
    if a.cv:
        a.cv.setFillColor(HexColor(ink));a.cv.drawPath(d,stroke=0,fill=1,fillMode=1)
    else:a.svg.append(f'<path fill="{ink}" d="{"".join(d)}"/>')
def keyline():
    return merge(Polygon([(0,14),(79,14),(66,0),(79,0),(100,22),(0,22)]),tube(0,29,100,24,12,8))
def key(a,x,y,w,col):
    shape(a,keyline(),x,y,w/100,col)
from form import monograms,dit
MARKS=monograms()
MARKS[2]=scale(keyline(),7.4,7.4,origin=(0,0))
def logo(a,x,y,w,unit=0,ink=BLACK):
    mark=MARKS[unit]
    x0,y0,r,b=mark.bounds
    z=w/(r-x0)
    shape(a,mark,x-x0*z,y+(.8*w-(b-y0)*z)/2-y0*z,z,ink)
def dit_logo(a,x,y,w,ink=BLACK):
    shape(a,dit(),x,y,w/1756,ink)
def lock(a,x,y,w,i=0,col=BLACK):
    name,en,_=UNITS[i]
    z=w/(width(name)+.06*(len(name)-1)-.07+1.87)
    logo(a,x,y+.10*z,1.29*z,i,col)
    X=x+1.87*z
    a.text(X-.035*z,y+.845*z,name,z,col,tr=.06*z)
    room=w-1.87*z
    size=min(.236*z,room/width(en))
    tr=min(.10*z,(room-size*width(en))/(len(en)-1))
    a.text(X,y+1.230*z,en,size,col,tr=tr)
def micro(a,x,y,w,h,col,seq='4151131212332152123211232'):
    d=w/sum(map(int,seq))
    for i,v in enumerate(map(int,seq)):
        if i%2==0:a.rect(x,y,d*v,h,col)
        x+=v*d
def reg(a,x,y,r,col):
    a.rect(x-r,y-.6,2*r,1.2,col);a.rect(x-.6,y-r,1.2,2*r,col)
def word(a,x,y,s,z,col=BLACK,tr=0,cut=False):
    a.text(x,y,s,z,col,tr=tr)
def decal(a,ink):
    micro(a,6,6,135,22,ink)
    a.text(3,83,'DIT',56,ink,tr=(width('L07',56,tr=1)-width('DIT',56))/2)
    a.text(3,132,'L07',56,ink,tr=1)
    a.rect(6,155,10,4,ink);a.rect(26,155,103,4,ink)
    reg(a,225,102,9,ink)
    a.text(6,211,'OC-07  /  104',19,ink,tr=1)
    key(a,193,182,54,ink)
def sign(a,i):
    col,bg=(WHITE,BLACK) if i!=1 else (BLACK,PAPER)
    a.rect(0,0,1120,360,bg)
    if i==0:
        logo(a,40,37,75,2,col)
        a.text(156,88,'光電實驗室',45,col,tr=2.4)
        a.text(1080,81,'DIT   /   SOE',25,col,align='r',tr=2)
        a.rect(40,123,1040,1,METAL)
        a.text(34,295,'L07',179,col)
        word(a,544,231,'OPTICS LAB',58,col,1.4,True)
        a.b(545,291,'光纖介面測試區',29,ICE)
        icon(a,989,211,88,'right',WHITE)
    elif i==1:
        lock(a,43,33,317,3,col)
        a.text(1078,94,'H04  /  L07',58,col,align='r')
        a.rect(43,137,1034,3,col)
        a.b(43,206,'光學耦合器',39,col);a.text(44,248,'OPTICAL COUPLER',21,col,tr=1.6)
        micro(a,817,182,254,58,col)
        a.text(1071,278,'OC-07-104',26,col,align='r',tr=2.2)
        a.b(45,328,'帝京理工大學  ·  光電學院',20,col)
        a.text(1070,325,'REV   02',17,col,align='r')
    elif i==2:
        a.rect(0,0,1120,360,STEEL)
        key(a,48,48,112,WHITE)
        a.text(40,301,'10',223,WHITE)
        a.rect(469,39,1,278,METAL)
        a.text(531,98,'帝京重工',50,col)
        a.b(532,210,'核心組裝廠',60,col)
        a.text(531,297,'ASSEMBLY   /   H04',32,col,tr=1.8)
        icon(a,980,42,74,'right',col)
def export():
    for col,t in [(BLACK,'墨色'),(WHITE,'反白')]:
        for i,(zh,en,code) in enumerate(UNITS):
            a=Draw(600,600)
            logo(a,0,60,600,i,col)
            a.save(f'單位識別/{code}-校標-{t}.svg',zh+' · '+code)
            a=Draw(1000,218 if i!=2 else 184)
            lock(a,5,5,986,i,col)
            a.save(f'單位識別/{code}-中英組合-{t}.svg',zh+' · '+en)
        a=Draw(900,380);dit_logo(a,7,7,882,col)
        a.save(f'單位識別/DIT-縮寫-{t}.svg','DIT')
        a=Draw(900,732)
        official(a,0,0,900,col)
        a.save('單位識別/帝京理工大學-校徽-'+t+'.svg','帝京理工大學')
        a=Draw(252,222)
        decal(a,col)
        a.save(f'裝備標識/微型貼標-{t}.svg','光纖介面')
        a=Draw(1000,530);key(a,0,0,1000,col)
        a.save(f'裝備標識/短幅標記-{t}.svg','短幅折返標記')
        for s in ['帝京理工','帝京理工大學','帝京重工','光電學院','光電實驗室']:
            a=Draw(round(width(s,1000,tr=50)),930)
            a.text(0,845,s,1000,col,tr=50)
            a.save(f'單位識別/{s}-純字標-{t}.svg',s)
    for tone,ink,spot in [('冰藍',BLACK,BLUE),('夜光',WHITE,FROST)]:
        a=Draw(900,732)
        official(a,0,0,900,ink,spot)
        a.save(f'單位識別/帝京理工大學-校徽-{tone}.svg','帝京理工大學 · 正式 · '+tone)
    for i,name in enumerate(['實驗室門牌','光學耦合器銘牌','組裝廠工位']):
        a=Draw(1120,360)
        sign(a,i)
        a.save('裝備標識/'+name+'.svg',name)
    for k,zh,_ in ICONS:
        a=Draw(24,24)
        icon(a,0,0,24,k,'currentColor')
        a.save('介面/圖示/'+k+'.svg',zh)
if __name__=='__main__':export()
