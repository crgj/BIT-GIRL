"""Fit small flexible joint bushings to disconnected distal hand components."""
import numpy as np
from scipy.sparse.csgraph import connected_components
from fit import adjacency,C

def estimate(v,f):
    n,labels=connected_components(adjacency(v,f),directed=False)
    main=np.bincount(labels).argmax()
    palm=v[(labels==main)&(v[:,2]<178)]
    pairs=[]
    for k in range(n):
        if k==main:continue
        part=v[labels==k]
        if part[:,2].max()>150:continue
        # Project each distal socket onto its proximal continuation; a plain nearest
        # neighbour can incorrectly jump laterally to an adjacent finger.
        end=part[part[:,2]>part[:,2].max()-3]
        low=end.mean(0)
        candidates=palm[(palm[:,2]>low[2]+2)&(palm[:,2]<low[2]+27)&(abs(palm[:,1]-low[1])<6.5)]
        delta=candidates-low
        forward=delta[:,0]*np.sign(low[0])
        score=(forward-.76*delta[:,2])**2+delta[:,1]**2+delta[:,2]**2*.52
        near=candidates[score<np.percentile(score,3)]
        high=near.mean(0)
        assert np.isfinite(high).all() and 1<np.linalg.norm(high-low)<44
        pairs.append([low,high])
    return np.array(pairs)
if __name__=='__main__':
    body=np.load(C/'part0.npz')
    pairs=estimate(body['v'],body['f'])
    print(pairs)
    assert len(pairs)==4
    np.save(C/'bushings.npy',pairs)
