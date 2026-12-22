"""One monotone rest-space chest field for the carrier, liner and tendon routes, in mm."""
import numpy as np
from fit import smooth

def thorax(v):
    output=v.copy()
    x,y,z=np.moveaxis(v,-1,0)
    r=np.abs(x)
    active=1.-smooth(r,101.,133.)
    active*=smooth(z,426.,505.)*(1.-smooth(z,688.,735.))
    active*=smooth(-y,18.,105.)
    bell=lambda a,b:np.exp(-((z-a)/b)**2)
    side=np.exp(-((r-55.)/40.)**2)
    # Separate bilateral camber from the sternum and soften the inframammary transition.
    rise=side*(13.1*bell(605.,36.)+5.8*bell(578.,21.)-13.4*bell(540.,27.)-3.1*bell(650.,22.))
    sternum=16.*bell(602.,69.)*np.exp(-(r/26.)**2)
    output[...,1]+=active*(sternum-rise+12.0*bell(684.,34.)+8.2*bell(538.,43.))
    return output

def cap_margin(vertices):
    x,y,z=np.moveaxis(vertices,-1,0)
    # Rolled lower edge around the axis of the deltoid, clearing the upper arm.
    return z-(633.+.0086*(y-10.)**2+.004*(np.abs(x)-199.)**2)

def carbon_patch(vertices):
    x,y,z=np.moveaxis(vertices,-1,0)
    return (abs(x)>132.)&(cap_margin(vertices)>-1.)&(abs(y-12.)<78.)
