"""Fit the station lens to explicit mechanical landmarks in plate 41.
Labels are expressed on a 710 px wide viewing copy. Distances in mm."""
from scipy.optimize import least_squares
import numpy as np,json
from pathlib import Path
import math
def project(x,points):
    az,el,d,px,py,scale=x
    a,b=np.radians([az,el])
    X,Y,Z=np.array(points).T
    u=(X*np.cos(a)-Z*np.sin(a))-px
    v=Y-py
    w=(X*np.sin(a)+Z*np.cos(a))
    ratio=d*scale/(d-w*np.cos(b)-v*np.sin(b))
    return np.stack([355+u*ratio,199.91+(-v*np.cos(b)+w*np.sin(b))*ratio],axis=1)
def pose(x,height=399.82):
    az,el,d,px,py,scale=x
    a,b=np.radians([az,el])
    center=np.array([px*np.cos(a),py,-px*np.sin(a)])
    pos=center+d*np.array([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)])
    return [pos.round(1).tolist(),center.round(1).tolist(),round(2*np.rad2deg(np.arctan(height/(2*d*scale))),3)]
def fit():
    # datum, reference landmarks, uncertainty in pixels
    fixed=[
       ([0,2093,-9],[355,59],3),([64,1679,159],[380,142],2),
       ([-163,1735,56],[325,131],3),([0,1218,9],[365,233],3),
       ([796,2229,460],[555,24],6),([659,1676,437],[519,131],8),
       ([-312,2220,866],[355,5],6),([312,2220,-866],[355,65],6)]
    desk=[
       ([-938,1206,11],[194,233],5),([829,1202,96],[541,215],5),
       ([-1210,942,283],[106,293],4),([1210,942,283],[639,270],4),
       ([-575,913,412],[296,291],6),([670,913,412],[548,273],6),
       ([-287,898,380],[351,299],6),([0,897,813],[447,314],8),
       ([-810,604,0],[245,354],8),([810,604,0],[556,322],8)]
    points,tgt,dev=map(np.array,zip(*(fixed+desk)))
    def residual(x,inspect=False):
        src=points.astype(float)
        src[len(fixed):,1]+=x[6]
        src[len(fixed):,0]+=x[7]
        measured=project(x[:6],src)
        if inspect:print(np.c_[tgt,np.round(measured,1)])
        return np.r_[((measured-tgt)/dev[:,None]).flatten(),(x[2]-4200)/850,(x[6]-58)/37,(x[7]-100)/40]
    x=least_squares(residual,[-19,2,4100,-25,1405,.21,60,100],bounds=([-40,-10,3000,-120,1300,.17,0,0],[-8,19,5900,100,1460,.25,88,136]),loss='soft_l1').x
    residual(x,True)
    print(x);print(pose(x[:6]))
    return x
if __name__=='__main__':fit()
