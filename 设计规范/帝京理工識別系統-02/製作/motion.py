"""L07 動態標誌。三維纖束的透視投影、弧長截斷、端面光暈與展環。"""
import numpy as np, cv2, math, subprocess, sys
from pathlib import Path
from base import ROOT
OUT=ROOT/'動效'
N=960;FPS=30;DURATION=8
rng=np.random.default_rng(703)
cv2.setNumThreads(3)
def ease(k):
    z=np.clip(k,0,1)
    return z*z*(3-2*z)
count=342
idn=np.arange(count)
theta=rng.uniform(-np.pi,np.pi,count)
length=rng.uniform(.35,1,count)
thick=rng.uniform(.38,1,count)
phase=rng.uniform(-1,1,count)
depth=rng.uniform(-1,1,count)
tilt=rng.normal(0,.07,count)
u=np.linspace(0,1,32)[None,:]
yy,xx=np.mgrid[:N,:N].astype('float32')/N
base=(240-19*((xx-.48)**2+(yy-.33)**2)*2+2*yy).astype(np.float32)
base=np.stack([base+1,base,base-1],axis=2)
shadow=np.exp(-((xx-.53)**2/.079+(yy-.55)**2/.086))*.16
def points(t):
    # 先束後開。各光纖有自己的方位、深度、相位與出射半徑。
    enter=ease((t-.15)/2.8)
    bend=ease((t-1.15)/1.85)
    rise=ease((t-2.03+phase*.20)/1.52)
    open_=ease((t-2.60+phase*.2)/2.74)
    squeeze=ease((t-3.88)/2.62)
    angle=theta*open_ + (1-open_)*phase*.16 + (1-squeeze)*.2*np.sin(2.8*t)+.18*t
    rad=angle[:,None]+.25*(1-u)+tilt[:,None]*u
    cut=ease((t-2.18)/1.55)
    fy=-.47+.62*enter+.12*length+.045*depth
    tails=1.14*(1-cut)+.18
    q=fy[:,None]-tails*(1-u)
    # 捻合、受力彎曲及兩支分流
    fx=.075*np.cos(theta[:,None]+q*6.1+t*1.55)+.112*np.sin(q*5+t*1.52)-q*.19
    fx+=.11*phase[:,None]+np.sign(depth[:,None])*bend*(q+.37)**2*.58+tilt[:,None]*.5
    fz=depth[:,None]*.126+.045*np.sin(theta[:,None]+q*7+t*1.56)
    # 先向上抬，扇形張開後收成有縱深的光圈
    r1=.114+.023*phase
    r2=.226+length*.128+.009*np.sin(t*3+theta*11)
    r=(r1[:,None]+(r2-r1)[:,None]*u)*(1.34-.34*squeeze)
    rz=(.20*depth[:,None]+.10*np.sin(3*rad+t))*(1-.64*squeeze)
    rx=r*np.sin(rad)
    ry=-r*np.cos(rad)+.242*(1-open_[:,None])
    rx+=.23*np.sin((1-u)*2.1)*np.sign(phase[:,None])*(1-open_[:,None])
    s=rise[:,None]
    x=fx*(1-s)+rx*s
    y=q*(1-s)+ry*s
    z=fz*(1-s)+rz*s
    zoom=1.9/(1.9-z)
    coords=np.stack([x*zoom+.5,y*zoom+.5],axis=-1)
    return np.round(coords*N).astype('int32'),z[:,-1],squeeze,cut

def draw(t):
    pts,z,settle,cut=points(t)
    
    # 起始高度在畫幅上緣，讓光纖從畫外生長。
    bg=base*(1-shadow[:,:,None]*settle)
    main=bg.astype('uint8')
    halo=np.zeros((N,N),np.uint8)
    n=int(40+302*ease((t-2.03)/1.85))
    order=np.argsort(z[:n])

    for i in order:
        p=pts[i]
        size=1+int(thick[i]*(17-14.25*cut))
        a=int(17+18*thick[i]+18*z[i])
        gleam=.5+.5*math.sin(t*3.55+theta[i]*11)
        # 每根以暗殼、反射條和琥珀色內芯分層。
        gold=(.22+.74*gleam)*cut
        color=(int(a+70*gold),int(a+143*gold),int(a+196*gold))
        cv2.polylines(main,[p],False,color,size,cv2.LINE_AA)
        if size>3:
            pp=p.copy()
            pp[:,0]-=int(size*.29)
            spec=int(50+gleam*43)
            cv2.polylines(main,[pp],False,(spec+3,spec,spec),max(1,size//8),cv2.LINE_AA)
        elif i%4==0:
            cv2.polylines(main,[p[:17]],False,(77,158,231),1,cv2.LINE_AA)
        scale=.43+.57*(.5+.5*math.sin(theta[i]*8+3.8*t+phase[i]*5))
        for b,j in enumerate([22,26,29]):
            heat=scale*(b+1)/3
            cv2.polylines(main,[p[j:]],False,(int(25+71*heat),int(33+157*heat),int(65+190*heat)),max(1,int(size*.7)),cv2.LINE_AA)
        tip=tuple(p[-1])
        radius=max(1,round((.48+.24*scale)*size))
        cv2.circle(main,tip,radius,(38,int(147+95*scale),255),-1,cv2.LINE_AA)
        if i%4!=1 or size>4:
            cv2.circle(main,tip,max(1,int(radius*.58)),(149,243,255),-1,cv2.LINE_AA)
            cv2.circle(halo,tip,radius*2,int(190*scale),-1,cv2.LINE_AA)
        if i%5==1:
            k=int((t*.48+length[i]*5)%1*30)
            cv2.circle(main,tuple(p[k]),max(1,size//6),(63,184,247),-1,cv2.LINE_AA)
    h=cv2.resize(halo,(N//4,N//4),interpolation=cv2.INTER_AREA)
    blur=cv2.GaussianBlur(h,(0,0),5.4)
    shine=cv2.resize(cv2.addWeighted(h,.69,blur,1.1,0),(N,N))
    for c,val in enumerate([.18,.51,.85]):
        main[:,:,c]=cv2.addWeighted(main[:,:,c],1,shine,val,0)
    if settle>.06:
        # 微刻度及中心校標由同一個向量母版光柵化，無真人或素材幀。
        alpha=ease((t-5.02)/1.5)
        overlay=main.copy()
        for j in range(72):
            ang=j*math.pi/36
            dx,dy=math.cos(ang),math.sin(ang)
            def polar(r):return (int(N*(.5+dx*r)),int(N*(.5+dy*r)))
            cv2.line(overlay,polar(.392),polar(.413 if j%6==0 else .399),(77,78,79) if j%6==0 else (146,145,143),1,cv2.LINE_AA)
        for poly in logo_outline():cv2.fillPoly(overlay,[poly],(24,18,14),lineType=cv2.LINE_AA)
        main=cv2.addWeighted(overlay,alpha,main,1-alpha,0)
    return main

from functools import lru_cache
@lru_cache(None)
def logo_outline():
    from identity import MARKS
    from shapely import get_parts
    return [np.round((np.array(p.exterior.coords)-[370,360])*.142+N/2).astype('int32')
            for p in get_parts(MARKS[0])]
def render(test=False):
    frames=[37,93,140,224]
    OUT.mkdir(exist_ok=True)
    if not test:
        args=['ffmpeg','-nostdin','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{N}x{N}','-r',str(FPS),'-i','-','-an','-vcodec','libx264','-crf','16','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'DIT-光纖接入.mp4')]
        proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    for i in frames if test else range(FPS*DURATION):
        im=draw(i/FPS)
        if i in frames:
            cv2.imencode('.png',im)[1].tofile(str(OUT/f'frame{i:03}.png'))
            if test:print(f'frame{i:03}.png')
        if not test:proc.stdin.write(im.tobytes())
    if not test:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('ffmpeg')
if __name__=='__main__':render('--proof' in sys.argv)
