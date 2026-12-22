"""Conform the two institutional master SVGs to the visible right shell, in mm."""
import re
from xml.etree import ElementTree as ET
from pathlib import Path
import numpy as np
import shapely as sh
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from raster import raster
from scipy.ndimage import map_coordinates
from fit import D

class Contours(BasePen):
    def __init__(self):
        super().__init__({})
        self.loops=[]
    def _moveTo(self,p): self.loops.append([p])
    def _lineTo(self,p): self.loops[-1].append(p)
    def _curveToOne(self,b,c,d):
        a,b,c,d=map(np.array,(self.loops[-1][-1],b,c,d))
        for t in np.linspace(0,1,13)[1:]:
            self._lineTo(tuple(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3))
    def _closePath(self):pass
    def _endPath(self):pass

def extract(node,parent):
    mat=parent.copy()
    for kind,coords in re.findall(r'(translate|scale)\(([^)]*)\)',node.get('transform','')):
        a=[float(x) for x in re.split('[ ,]+',coords)]
        if kind=='scale':mat=mat@np.diag((a[0],a[-1],1.))
        else:mat=mat@np.array([[1,0,a[0]],[0,1,a[1]],[0,0,1]])
    if node.tag.endswith('path'):
        pen=Contours()
        parse_path(node.attrib['d'],pen)
        shape=sh.Polygon()
        for ring in pen.loops:
            points=np.asarray(ring)@mat[:2,:2].T+mat[:2,2]
            if node.get('stroke-width'):
                shape=sh.LineString(points).buffer(float(node.get('stroke-width'))*.5,cap_style='flat')
            elif len(ring)>=3:
                shape=shape.symmetric_difference(sh.Polygon(points).buffer(0))
        yield shape
    for child in node:yield from extract(child,mat)

def stamp(head,v,f):
    label='头侧_墨色' if head else '肩部_反白'
    source=D.parent/'地下核心组装车间'/'08_机体标识'/(label+'_BL-01.svg')
    svg=ET.parse(source).getroot()
    w,h=map(float,svg.get('viewBox').split()[2:])
    s=(26 if head else 68)/w
    # Facing right on the plate. Screen horizontal points towards -Y.
    u0,z0=(66,993) if head else (-10,694)
    area=sh.union_all(list(extract(svg,np.eye(3))))
    grid=13 if head else 19
    x,y=np.meshgrid(np.arange(0,w,grid),np.arange(0,h,grid))
    cells=sh.box(x.ravel(),y.ravel(),x.ravel()+grid,y.ravel()+grid)
    pieces=sh.intersection(cells[sh.intersects(area,cells)],area)
    tris=sh.get_parts(sh.constrained_delaunay_triangles(pieces))
    tris=tris[sh.area(tris)>1.e-7]
    p=sh.get_coordinates(tris).reshape(-1,4,2)[:,:3]
    # Clockwise in SVG is opposite to the visible orientation after the Z flip.
    planar=(p-[w/2,h/2])*[s,-s]
    e=planar[:,1:]-planar[:,:1]
    flip=e[:,0,0]*e[:,1,1]<e[:,0,1]*e[:,1,0]
    planar[flip]=planar[flip,::-1]
    yz,idx=np.unique(np.round(planar.reshape(-1,2),7),axis=0,return_inverse=True)
    # Depth test the actual FBX triangles at the projected coordinates.
    scale=26
    a,b=int(w*s*scale)+16,int(h*s*scale)+16
    proj=np.column_stack(((-v[:,1]-u0)*scale+a/2,(z0-v[:,2])*scale+b/2,-v[:,0])).astype('f')
    mask=(abs(proj[:,0]-a/2)<a/2+100)&(abs(proj[:,1]-b/2)<b/2+100)&(v[:,0]<0)
    fs=f[mask[f].any(1)]
    _,depth=raster(proj,fs,np.ones((len(fs),1),'uint8'),a,b)
    d=map_coordinates(depth,[-yz[:,1]*scale+b/2,yz[:,0]*scale+a/2],order=1)
    assert d.min()>(45 if head else 175),(d.min(),d.max())
    xyz=np.column_stack((-d-.13,-u0-yz[:,0],z0+yz[:,1]))
    faces=idx.reshape(-1,3)
    print(label,len(xyz),len(faces),xyz.min(0),xyz.max(0),flush=True)
    return xyz,faces
