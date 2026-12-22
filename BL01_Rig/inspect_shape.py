import numpy as np,cv2,sys
from scipy.ndimage import maximum_filter
def show(views,xy,w,h,scale,offsets):
 out=[]
 for h0,z0,color in views:
    x,y,z=h0
    for x1,y1 in [(x,-y),(y,x),(-x,y)]:
        u=np.rint(x1*scale+w/2).astype('i'); v=np.rint(h-(z-z0)*scale-15).astype('i')
        ok=(u>=1)&(u<w-1)&(v>=1)&(v<h-1)
        a=np.full(w*h,-1000.,'f')
        ids=v[ok]*w+u[ok]
        np.maximum.at(a,ids,y1[ok]*scale)
        a=maximum_filter(a.reshape(h,w),size=3)
        work=cv2.GaussianBlur(a,(3,3),.7)
        q,p=np.gradient(work)
        lum=(.64+.30*(1+.5*p-.7*q)/np.sqrt(1+p*p+q*q))*178
        lum[a<-999]=241;out.append(lum)
 return np.hstack(out).astype('uint8')
if __name__=='__main__':
 for i in range(2):
    src=np.load('cache/src%d_0.npz'%i)
    v=src['v']
    print(i,len(v))
    for z in np.arange(0,1.11,.025):
        band=v[np.abs(v[:,2]-z)<.006,:2]
        if len(band):print('%.3f'%z,len(band),np.round(np.r_[band.min(0),band.max(0)],3))
    img=show([(v.T,0,None)],0,425 if not i else 664,785,670,0)
    cv2.imwrite('checks/src%d.png'%i,img)
