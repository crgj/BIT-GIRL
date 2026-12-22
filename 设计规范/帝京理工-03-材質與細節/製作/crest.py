"""DIT formal mark. Two cubic profiles, reflected at x=76, plus an optical index."""
from vector import width
INK='#0C1015'
SNOW='#FBFCFD'
FROST='#91C4FF'
BLUE='#3068DE'
NAME='帝京理工大學'
EN='DIJING INSTITUTE OF TECHNOLOGY'
# Each contour is defined on the right half of a 152 x 94 master.
ARMS=(
 ((5,52),(5,8),(5,-28,29,-42,76,-42),(62,-24),(34,-24,23,-10,23,14),(23,52)),
 ((30,46),(30,13),(30,-5,40,-15,61,-15),(47,3),(45,6,45,10,45,15),(45,31)))
def emblem(a,x,y,w,ink=INK,spot=None):
    s=w/152
    for sign in (-1,1):
        for profile in ARMS:
            if a.cv: p=a.cv.beginPath()
            else: d=[]
            for j,block in enumerate(profile):
                pts=[]
                for i in range(0,len(block),2):
                    u=x+s*(76+sign*block[i]);v=y+s*(42+block[i+1])
                    pts.extend([u,a.H-v if a.cv else v])
                if a.cv:
                    (p.moveTo if j==0 else p.curveTo if len(pts)>2 else p.lineTo)(*pts)
                else:d.append(('M' if j==0 else 'C' if len(pts)>2 else 'L')+' '.join(f'{z:.5f}' for z in pts))
            if a.cv:
                from reportlab.lib.colors import HexColor
                p.close();a.cv.setFillColor(HexColor(ink));a.cv.drawPath(p,fill=1,stroke=0)
            else:a.svg.append(f'<path d="{" ".join(d)}Z" fill="{ink}"/>')
    a.line([(x+s*i,y+s*j) for i,j in [(60,0),(92,0),(76,31)]],spot or ink,fill=True)
def official(a,x,y,w,ink=INK,spot=None):
    # stacked artwork, 300 x 244. Both baselines stay level.
    s=w/300
    emblem(a,x+36*s,y+8*s,228*s,ink,spot)
    a.text(x+150*s,y+204*s,NAME,32*s,ink,tr=7.2*s,align='c')
    z=12.7*s
    a.text(x+150*s,y+237*s,EN,z,ink,tr=(277*s-width(EN,z))/(len(EN)-1),align='c')
def horizontal(a,x,y,w,ink=INK,spot=None):
    s=w/704
    emblem(a,x+6*s,y+11*s,210*s,ink,spot)
    a.text(x+273*s,y+88*s,NAME,54*s,ink,tr=8*s)
    z=17*s
    a.text(x+275*s,y+130*s,EN,z,ink,tr=(384*s-width(EN,z))/(len(EN)-1))
