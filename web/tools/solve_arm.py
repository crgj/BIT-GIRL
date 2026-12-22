"""Regenerate the six joint coordinates of each 5 mm waypoint in the lab frame."""
import numpy as np, json
from pathlib import Path
from scipy.optimize import least_squares

socket=np.array([64,1679,159.])
withdraw=np.array([.94,.08,np.sqrt(.11)])
side=np.cross(withdraw,[0,1,0])
side/=np.linalg.norm(side)
target=np.column_stack([np.cross(side,withdraw),side,-withdraw])
target[:,1]*=-1
def forward(q):
    r=np.sqrt(3)/2
    m=np.array([[1.,0,0,920*r],[0,0,-1,2168],[0,1,0,460],[0,0,0,1]])
    out=[m[:3,3]]
    for t,d,a,alpha in zip(q,[90.5,0,0,133.3,99.7,99.6],[0,-425,-392.2,0,0,0],np.deg2rad([90,0,0,90,-90,0])):
        c,s=np.cos(t),np.sin(t)
        ca,sa=np.cos(alpha),np.sin(alpha)
        m=m@np.array([[c,-s*ca,s*sa,c*a],[s,c*ca,-c*sa,s*a],[0,sa,ca,d],[0,0,0,1]])
        out.append(m[:3,3])
    out.append(m[:3,3]+145*m[:3,2])
    return np.array(out),m[:3,:3]
def error(q,offset):
    points,axes=forward(q)
    return np.r_[points[-1]-socket-offset*withdraw,(axes-target).reshape(-1)*150]
def solve():
    q=np.array([.167,-1.25,1.19,-.02,1.4,-1.556])
    poses=[]
    for offset in range(0,301,5):
        q=least_squares(error,q,args=(offset,),gtol=1e-11).x
        assert np.linalg.norm(error(q,offset))<1e-5
        poses.append(q.round(10).tolist())
        if offset in (0,300):print(offset,forward(q)[0].round(1))
    assert np.max(np.abs(np.diff(poses,axis=0)))<.12
    (Path(__file__).resolve().parents[1]/'assets/approach.json').write_text(json.dumps(poses))
if __name__=='__main__':solve()
