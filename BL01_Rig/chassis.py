"""Conformal pipe liner and segmented dorsal couplers. All coordinates are millimetres in rest space."""
import numpy as np
from scipy.ndimage import maximum_filter, minimum_filter, gaussian_filter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from fit import section,pack_weights,C,adjacency
from trim import surfaces
from raster import raster

def inner_volume(v,faces,seeds):
    """Contour a smooth eroded interior. X ray parity is invariant to the open horizontal wrist cuts."""
    from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkPolyData,vtkCellArray,vtkImageData
    from vtkmodules.vtkImagingStencil import vtkPolyDataToImageStencil,vtkImageStencilToImage
    from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D
    step=1.24
    origin=v.min(0)-step*np.array([4.17,4.24,4.317])
    size=np.ceil((v.max(0)-origin)/step).astype(int)+5
    pts=vtkPoints();pts.SetData(numpy_to_vtk(v,deep=True))
    polys=vtkCellArray()
    polys.SetData(3,numpy_to_vtkIdTypeArray(faces.astype(np.int64).ravel(),deep=True))
    pd=vtkPolyData();pd.SetPoints(pts);pd.SetPolys(polys)
    parity=vtkPolyDataToImageStencil()
    parity.SetInputData(pd);parity.SetOutputOrigin(*origin);parity.SetOutputSpacing(step,step,step)
    parity.SetOutputWholeExtent(0,size[0]-1,0,size[1]-1,0,size[2]-1)
    occ=vtkImageStencilToImage();occ.SetInputConnection(parity.GetOutputPort())
    occ.SetInsideValue(1);occ.SetOutsideValue(0);occ.SetOutputScalarTypeToUnsignedChar();occ.Update()
    vox=vtk_to_numpy(occ.GetOutput().GetPointData().GetScalars()).reshape(tuple(size[::-1]))
    near=np.zeros_like(vox)
    indices=np.rint((seeds-origin)/step).astype(int)
    near[tuple(indices.T[::-1])]=1
    # Restrict the internal insert to regions behind clear struts, preserve a cavity in the body.
    interior=minimum_filter(vox,size=3,mode='constant')*maximum_filter(near,size=13,mode='constant')
    scalar=gaussian_filter(interior.astype('f'),sigma=.81,mode='constant')
    img=vtkImageData();img.SetDimensions(*size);img.SetSpacing(step,step,step);img.SetOrigin(*origin)
    img.GetPointData().SetScalars(numpy_to_vtk(scalar.ravel()))
    surface=vtkFlyingEdges3D();surface.SetInputData(img)
    surface.ComputeNormalsOff();surface.SetValue(0,.653);surface.Update()
    poly=surface.GetOutput()
    inside=vtk_to_numpy(poly.GetPoints().GetData()).copy()
    wall=vtk_to_numpy(poly.GetPolys().GetConnectivityArray()).reshape(-1,3).astype('i')
    # Relax slivers around voxel corners before sampling the deformation field.
    near_vertices=adjacency(inside,wall)
    for _ in range(2):
        inside=.48*inside+.52*(near_vertices@inside)
    ids=cKDTree(v).query(inside,workers=6)[1]
    depth=np.linalg.norm(inside-v[ids],axis=1)
    assert np.isfinite(inside).all() and len(inside)>100000
    return inside,wall,ids,depth

def shell(v,f,labels):
    tri=v[f]
    centres=tri.mean(1)
    fibre=np.load(C/'detail.npz')['fibres'][:,::2,:].reshape(-1,3)
    # Continuous fibre proximity softens the contact under the yarn; no painted triangle cut-offs.
    dist=cKDTree(fibre).query(v,workers=6)[0]
    ramp=np.clip((8.2-dist)/6.5,0.,1.)
    bed=(ramp*ramp*(3.-2.*ramp)).astype('f')
    labels[np.isin(labels,['02','07','11','13'])]='14'
    spine=backbone(v,f,centres,labels)
    inside,wall,ids,offset=inner_volume(v,f,centres[labels=='14'])
    # Latitudinal seals follow each run; transverse struts use a lateral coordinate.
    x,y,z=inside.T
    t=np.where((z>656)&(z<764)&(abs(x)>26)&(abs(x)<135),abs(x)+.35*z,
         np.where((z<202)&(abs(x)<138),abs(x)+.22*z,z+.19*np.abs(x)+.18*y))
    t+=1.1*np.sin(.08*x+.088*z)
    print('liner',len(ids),'depth percentiles',np.percentile(offset,[1,10,50,90,99]),'dorsal sockets',len(spine),flush=True)
    return dict(bed=bed,inside=inside,inner_faces=wall,parents=ids,depth=offset,course=t.astype('f'),spine=spine)

def backbone(v,f,centres,labels):
    x,y,z=v.T
    fs=f[(abs(x[f])<23).any(1)]
    _,d=raster(np.c_[x*3+60,z*2,y].astype('f'),fs,np.ones((len(fs),1),'uint8'),121,1660)
    p=gaussian_filter1d(d[:,55:66].max(1),1.9)
    # Remove the broad lumbar curvature before detecting gaps and local barrels.
    diff=p-gaussian_filter1d(p,20.)
    bright=(diff>.05)&(np.arange(len(p))>385)&(np.arange(len(p))<1608)
    crossings=np.flatnonzero(np.diff(np.r_[False,bright,False].astype(int)))
    groups=[]
    for lo,hi in crossings.reshape(-1,2):
        mid=(hi+lo)//2
        if hi-lo>=16 and np.max(diff[lo:hi])>1.1:groups.append([.5*mid,p[mid],(hi-lo)*.5])
    assert 16<=len(groups)<=26,groups
    a,b,h=centres.T
    exposed=(abs(a)<17.2)&(b>np.interp(h*2,np.arange(len(p)),p)-20)&(h>187)&(h<809)
    labels[exposed]='17'
    barrel=np.zeros(len(f),bool)
    for hz,depth,width in groups:
        barrel|=(abs(h-hz)<.52*width+1.15)&(b>depth-15)
    labels[barrel&exposed]='16'
    return np.asarray(groups)

def main():
    a=np.load(C/'part0.npz')
    ind=surfaces(a,False)
    v,f,uv,codes=section(a['v'],a['f'],a['uv'],ind,205.4,1,abs(a['v'][:,0])>182.)
    assert not np.any((abs(v[:,0])>180)&(v[:,2]<205.35)),'unexpected wrist cut'
    names,w=pack_weights(v,False)
    labels=a['types'][codes]
    layers=shell(v,f,labels)
    types,ids=np.unique(labels,return_inverse=True)
    print(list(zip(types,np.bincount(ids))),flush=True)
    np.savez(C/'body_v3.npz',v=v,f=f,uv=uv,types=types,ids=ids,bones=names,w=w,**layers)
if __name__=='__main__':main()
