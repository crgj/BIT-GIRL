from raster import *
lut={'PF':235,'02':207,'03':43,'04':40,'05':14,'06':81,'07':171,'11':202,'13':232}
a=[];b=[];l=[]
for i in range(2):
    d=np.load(f'cache/part{i}.npz')
    v=d['v']*.001; f=d['f']
    b.append(f+sum(len(p) for p in a));a.append(v)
    l.append(np.array([lut[key] for key in d['types']],'uint8')[d['ids']])
img=ortho(np.vstack(a),np.vstack(b),np.concatenate(l)[:,None],scale=1220,w=760,h=1390)
cv2.imwrite('checks/mat.png',img)
img=ortho(v,f,l[-1][:,None],xy=(1.106,0.),scale=1777,w=526,h=505)
cv2.imwrite('checks/mask.png',img)
