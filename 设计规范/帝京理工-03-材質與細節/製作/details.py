"""獨立貼花母版，向量及透明貼圖同源。"""
from vector import Draw,ROOT,width,pi,cos,sin
import math,json
import resvg_py
INK='#0B1017'
SNOW='#F5F8FA'
LABELS={
 'D':('機身銘牌',600,200,['光學模組','光電實驗室','接點編號','設備批號','纖維織標','表面規格']),
 'K':('定位標記',300,300,['光軸中心','旋向刻度','鎖定位置','四角基準','接點矩陣','光路切換']),
 'S':('結構紋樣',600,240,['等高環紋','漸密透孔','分流接縫','折返槽','交錯織邊','導光條']),
 'T':('版面元素',600,200,['光學標題','實驗室索引','製程側標','微型規格欄','分級標尺','頁角座標'])}
def cross(a,x,y,r,w,c):
    a.rect(x-r,y-w/2,2*r,w,c);a.rect(x-w/2,y-r,w,2*r,c)
def bars(a,x,y,w,h,c,seq='211411121112323311111213211313111211311331'):
    pitch=w/sum(map(int,seq))
    for j,b in enumerate(map(int,seq)):
        if j%2==0:a.rect(x,y,b*pitch,h,c)
        x+=b*pitch
def arch(a,x,y,r,start,end,c,t):
    angles=[math.radians(start+(end-start)*j/96) for j in range(97)]
    a.line([(x+r*cos(b),y+r*sin(b)) for b in angles],c,t)
def optical(a,x,y,s,c):
    f=s/100
    a.line([(x+i*f,y+j*f) for i,j in [(0,14),(79,14),(66,0),(79,0),(100,22),(0,22)]],c,fill=True)
    a.rect(x+12*f,y+29*f,76*f,8*f,c);a.rect(x+12*f,y+45*f,76*f,8*f,c)
    for u,l in [(12,90),(88,-90)]:arch(a,x+u*f,y+41*f,8*f,l,l+180,c,8*f)
def ellipse(a,x,y,rx,ry,c,w,n=3.6):
    pts=[]
    for j in range(257):
        t=j*pi/128
        f=lambda b:math.copysign(abs(b)**(2/n),b)
        pts.append((x+rx*f(cos(t)),y+ry*f(sin(t))))
    a.line(pts,c,w)
def label(a,i,c):
    t=a.text
    if i==1:
        t(9,143,'L07',139,c,tr=2)
        a.rect(395,44,2,99,c)
        optical(a,444,42,103,c)
        t(443,144,'OP / 03',19,c,tr=1.4)
        for x in [16,583]:cross(a,x,181,6,1.7,c)
    if i==2:
        optical(a,16,59,148,c)
        t(219,95,'光電實驗室',57,c,tr=4)
        t(220,153,'ELECTRO OPTICS',26,c,tr=4)
        a.rect(220,177,350,2,c)
    if i==3:
        t(15,93,'A  /  12',67,c,tr=1)
        t(17,166,'FIBER  IN',42,c,tr=3)
        a.line([(356,99),(570,99)],c,9)
        a.line([(511,40),(570,99),(511,158)],c,9)
        for x in (358,379,400):a.rect(x,35,9,20,c)
    if i==4:
        bars(a,17,18,303,65,c)
        t(16,138,'OC-07-104',41,c,tr=3)
        a.b(18,179,'光學耦合器　／　光電學院',21,c)
        t(578,49,'DIT',24,c,align='r',tr=2)
        t(578,172,'REV.03',22,c,align='r',tr=1)
        cross(a,442,102,14,2,c)
    if i==5:
        t(14,87,'DHI',84,c,tr=7)
        t(13,163,'H04',75,c,tr=4)
        a.rect(280,26,3,139,c)
        a.b(326,57,'帝京重工',32,c,tr=3)
        t(327,108,'ASSEMBLY',25,c,tr=1.4)
        bars(a,328,141,229,24,c)
    if i==6:
        cross(a,33,48,13,3,c)
        t(87,60,'MAT.   /   M01',32,c,tr=1.7)
        a.rect(17,94,565,2,c)
        t(18,156,'POLAR WEAVE',32,c,tr=1.6)
        t(581,157,'32 MM',26,c,align='r')
        for x in [514,536,558]:a.line([(x,60),(x+16,35)],c,6)
def gauge(a,i,c):
    if i==1:
        for r in [61,108]:a.ring(150,150,r,c,2)
        for k in range(4):
            t=k*pi/2
            a.line([(150+b*cos(t),150+b*sin(t)) for b in (34,134)],c,3)
        cross(a,150,150,12,4,c)
    if i==2:
        for j in range(60):
            angle=j*pi/30
            a.line([(150+r*cos(angle),150+r*sin(angle)) for r in (101 if j%5 else 83,131)],c,2 if j%5 else 4)
        a.text(150,162,'07',39,c,align='c')
        a.line([(151,70),(161,89),(141,89)],c,fill=True)
    if i==3:
        for j in [0,180]:arch(a,150,150,109,19+j,162+j,c,10)
        a.rect(144,19,12,52,c);a.rect(144,229,12,52,c)
        optical(a,96,121,108,c)
    if i==4:
        for dx in [-1,1]:
            for dy in [-1,1]:
                a.line([(150+dx*u,150+dy*v)for u,v in [(58,112),(112,112),(112,58)]],c,5)
        cross(a,150,150,42,3,c)
        a.ring(150,150,8,c,2)
    if i==5:
        # Six-channel contact plate.
        for j in range(5):
            for k in range(5):
                if (j,k) in [(0,0),(4,4),(0,4),(4,0),(2,2)]:continue
                a.ring(54+j*48,54+k*48,12,c,6 if k==2 else 3)
        a.rect(142,142,16,16,c)
    if i==6:
        for r in [82,113]:
            arch(a,150,150,r,-62,64,c,5)
            arch(a,150,150,r,117,243,c,5)
        a.rect(140,51,20,59,c);a.rect(140,190,20,59,c)
        a.ring(150,150,23,c,10)
def relief(a,i,c):
    if i==1:
        for j in range(19):ellipse(a,300,121,24+14*j,12+5.2*j,c,1.65,3.5)
    if i==2:
        for x in range(29):
            for y in range(10):
                r=.8+5.8*(sin(pi*(x+.5)/29)**2)*(sin(pi*(y+.5)/10)**.7)
                # Closed circles, exact centering on a staggered pitch.
                u=16+x*20+(y%2)*8;v=29+y*20
                a.line([(u+r*cos(j*pi/12),v+r*sin(j*pi/12))for j in range(24)],c,fill=True)
    if i==3:
        for dy in [-1,1]:
            a.line([(x,120+dy*(6+79/(1+math.exp(-(x-388)/22)))) for x in range(4,598,2)],c,3.5)
        for x in (40,66,92):a.rect(x,81,14,6,c)
        for x in (520,554):cross(a,x,120,8,2,c)
    if i==4:
        for j in range(6):
            y=30+j*15
            a.line([(12,y),(339-j*6,y),(443-j*6,y+104),(587,y+104)],c,4)
    if i==5:
        for u in range(18,584,16):
            for j in range(3):
                y=66+42*j
                a.line([(u,y),(u+9,y+17),(u,y+34)],c,3.4)
        a.rect(9,41,580,2,c);a.rect(9,201,580,2,c)
    if i==6:
        for j in range(3):
            y=49+62*j
            for m in range(j+1):
                w=(498-14*j)/(j+1)
                x=49+m*(w+14)
                a.rect(x,y,w,12,c)
                for u in (x,x+w):a.ring(u,y+6,3,c,6)
        for x in (13,585):a.rect(x,37,2,166,c)
def typeplate(a,i,c):
    t=a.text
    if i==1:
        t(7,99,'OPTICS',106,c,tr=3.6)
        a.b(11,166,'光電實驗室',27,c,tr=3)
        t(582,164,'L07',27,c,align='r',tr=3.1)
    if i==2:
        t(9,89,'L',91,c)
        bars(a,127,24,454,65,c)
        t(12,167,'LABORATORY',41,c,tr=4.1)
        t(577,166,'07',40,c,align='r')
    if i==3:
        optical(a,16,30,96,c)
        t(150,74,'FORM    /    FINISH',28,c,tr=2)
        a.rect(15,108,566,2,c)
        for j,s in enumerate(['DIT','MATERIALS','03','01 / 06']):t([15,127,410,575][j],163,s,21,c,tr=1,align='r' if j==3 else 'l')
    if i==4:
        a.b(14,53,'光電學院　／　材料實驗室',26,c)
        t(16,109,'SURFACE RESEARCH',26,c,tr=1.85)
        t(16,167,'DIJING INSTITUTE OF TECHNOLOGY',16,c,tr=1)
        cross(a,555,42,14,2,c);cross(a,555,162,14,2,c)
    if i==5:
        for j in range(51):
            x=16+j*11.3
            a.rect(x,75 if j%5==0 else 112,2,60 if j%5==0 else 23,c)
            if j%10==0:t(x,57,str(j).zfill(2),18,c,align='c')
        a.rect(16,143,567,2,c);t(16,181,'INDEX   /   05',16,c,tr=1.3)
    if i==6:
        cross(a,36,41,16,3,c)
        t(90,54,'03   /   12',30,c,tr=2)
        for i,x in enumerate([373,422,471,521,570]):
            a.ring(x,42,6,c,4 if i!=2 else 12)
        a.line([(17,92),(579,92),(579,172)],c,2)
        t(17,155,'MATERIAL STUDIES',22,c,tr=1)
def detail(a,key,col):
    {'D':label,'K':gauge,'S':relief,'T':typeplate}[key[0]](a,int(key[1:]),col)
def export():
    files=[]
    for group,(cat,w,h,names) in LABELS.items():
        for i,name in enumerate(names,1):
            key=group+str(i).zfill(2)
            for tone,color in [('墨色',INK),('反白',SNOW)]:
                a=Draw(w,h)
                detail(a,key,color)
                path=f'元件/{tone}/{key}'
                a.save(path+'.svg',f'{key} · {name} · {tone}')
                png=resvg_py.svg_to_bytes(svg_path=str(ROOT/(path+'.svg')),width=1800)
                (ROOT/(path+'.png')).write_bytes(png)
            files.append(dict(code=key,title=name,group=cat,width=w,height=h))
    (ROOT/'元件/index.json').write_text(json.dumps(files,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':export()
