"""Paint the under-chin falloff in the existing skin UVs, limited to the exposed throat."""
from pathlib import Path
import bpy
import numpy as np
ns=bpy.app.driver_namespace
im=bpy.data.images['Kagari_DF_FacialAlbedo']
w,h=im.size
assert (w,h)==(2048,2048)
key='r6-throat-unpainted'
if key not in ns:
    ns[key]=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1].copy()
px=ns[key].copy()
o=bpy.data.objects['Superhero_Female'];me=o.data
uv=me.uv_layers[0].data
me.calc_loop_triangles()
strength=np.zeros((h,w),dtype=np.float32)
owners=np.zeros((h,w),dtype=np.bool_)
forbidden=np.zeros((h,w),dtype=np.bool_)
def smooth(a,b,v):
    u=np.clip((v-a)/(b-a),0,1)
    return u*u*(3-2*u)
for tri in me.loop_triangles:
    p=np.asarray([me.vertices[i].co[:] for i in tri.vertices],dtype=np.float32)*1000

    u=np.asarray([(uv[j].uv.x*w,(1-uv[j].uv.y)*h)for j in tri.loops],dtype=np.float32)
    ix=max(0,int(np.floor(u[:,0].min())));iy=max(0,int(np.floor(u[:,1].min())))
    ax=min(w,int(np.ceil(u[:,0].max()+1)));ay=min(h,int(np.ceil(u[:,1].max()+1)))
    if ax<=ix or ay<=iy:continue
    ii,jj=np.mgrid[iy:ay,ix:ax]
    q1,q2=u[1]-u[0],u[2]-u[0]
    det=float(q1[0]*q2[1]-q1[1]*q2[0])
    if abs(det)<1e-6:continue
    s=((jj+.5-u[0,0])*q2[1]-(ii+.5-u[0,1])*q2[0])/det
    t=((ii+.5-u[0,1])*q1[0]-(jj+.5-u[0,0])*q1[1])/det
    inside=(s>=-.002)&(t>=-.002)&(s+t<=1.002)
    xyz=p[0]+(p[1]-p[0])*s[...,None]+(p[2]-p[0])*t[...,None]
    x,y,z=(xyz[...,j] for j in range(3))
    # A soft, skin-warm transition is strongest on the exposed lateral neck.
    # Fade out toward the face, the shoulder and all back-of-neck UVs.
    zone=smooth(1520,1536,z)*smooth(1585,1566,z)*smooth(61,48,np.abs(x))
    zone*=smooth(-63,-43,y)*smooth(71,47,y)
    amount=zone*(.20+.104*np.exp(-((z-1552)/16)**2))*inside
    strength[iy:ay,ix:ax]=np.maximum(strength[iy:ay,ix:ax],amount)
    owners[iy:ay,ix:ax]|=inside
    forbidden[iy:ay,ix:ax]|=inside&((z<=1515)|(z>=1586)|(np.abs(x)>62)|(y<-64)|(y>72))
assert np.all(strength[~owners]==0)
recent=px[:,:,:3]
# Bleed three taps onto immediately neighboring texels to prevent bright UV
# seams in linear mipmaps, never extending onto another actual face island.
adj=strength.copy()
for i in range(2):
    pad=np.pad(adj,1,mode='edge')
    adj=np.maximum.reduce((pad[1:-1,1:-1],pad[:-2,1:-1],pad[2:,1:-1],pad[1:-1,:-2],pad[1:-1,2:]))*.95
m=np.where(forbidden,0.,np.where(owners,strength,adj))[...,None]
assert not m[forbidden].any()
recent*=1.-m*np.array([.81,1.,1.04])
im.pixels.foreach_set(np.clip(px,0,1)[::-1].ravel())
im.update()
im.filepath_raw=str(Path(bpy.data.filepath).parent/(im.name+'.png'))
im.file_format='PNG'
im.save();im.pack()
print('Localized under-jaw paint texels:',int(np.count_nonzero(m)),'peak',float(m.max()), 'forbidden atlas overlap masked', int(np.count_nonzero(forbidden & (strength>0))))
bpy.context.view_layer.update()
