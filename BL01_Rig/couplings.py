"""Cable terminations. Axial stations in mm, one rigid skinned assembly per socket."""
import numpy as np
from mechanics import Assembly

def add_terminals(mesh,skin,collection,ports,points,bones,weights):
    g=Assembly()
    for i,(port,site) in enumerate(zip(ports,points)):
        g.owner=i
        p,axis,r,h,view=port[:3],port[3:6],*port[6:]
        n=np.array([0.,view,0.])
        # Spigot enters the bonded backing plate. Central ferrule is inset into its boss.
        g.turn(site,n,[(-1.8,.1),(-1.8,.7*r),(-.25,.7*r),(-.16,r+.58),(.54,r+.58),
                       (.84,r+.38),(.84,.7*r),(r+.3,.58*r),(r+.3,.1)],'17',24)
        g.turn(site,n,[(.4,r+.3),(.45,r+.64),(.68,r+.62),(.70,r+.28)],'18',24)
        # Compression disk takes up each individual fibre before it leaves the common bore.
        g.turn(p,axis,[(-1.55,.018),(-1.48,r-.35),(-1.1,r+.12),(.28,r+.12),(.28,.018)],'05')
        g.turn(p,axis,[(-1.34,r-.33),(-1.17,r+.22),(-.79,r+.54),(.54,r+.54),
                       (.84,r+.39),(.92,r+.27),(.92,r-.06),(-.9,r-.06)],'18')
        g.turn(p,axis,[(.72,r),(.75,r+.23),(.98,r+.4),(1.39,r+.4),(1.49,r+.21),(1.5,r)],'04')
        g.turn(p,axis,[(1.36,r+.04),(1.47,r+.32),(1.8,r+.39),(h-.52,r+.27),
                       (h-.14,r+.32),(h,r+.2),(h,r+.04)],'14')
        g.turn(p,axis,[(1.56,r+.32),(1.63,r+.49),(1.99,r+.49),(2.06,r+.32)],'18')
        g.turn(p,axis,[(h-.9,r+.25),(h-.81,r+.39),(h-.64,r+.39),(h-.58,r+.24)],'17')
    ob=mesh('Ferrules | 肌束接座',collection,*g.arrays())
    ids=np.concatenate(g.owners)
    ob.data.attributes.new('SocketId','INT','POINT').data.foreach_set('value',ids)
    skin(ob,bones,weights[ids])
