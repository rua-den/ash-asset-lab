"""Only replace the authored iris atlas; R10 face, scar, eyebrows and hair textures untouched."""
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
o=bpy.context.scene.objects['Eyes'];m=o.data.materials[0]
assert m.name=='KGR_R10_Globe'
node=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
assert node.image.size[:]==(256,256)
a=np.empty((256,256,4),np.float32);node.image.pixels.foreach_get(a.reshape(-1))
P=a[::-1].copy();Q=P[:,:,:3];y,x=np.mgrid[:256,:256];dx=x-126.8;dy=y-127.7
r=np.hypot(dx,dy);ang=np.arctan2(dy,dx)
def g(x,w):return np.exp(-(x/w)**2)
def s(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
# Intensify actual iris structure and catchlight without whitening the sclera.
# This iris is authored analytically; no reference pixels enter the asset.
depth=g(r-17.5,5.9)*(1-.33*g(dy+13.,6.8))
q=(.59*np.sin(47*ang+.35*r)+.22*np.sin(72*ang-.17*r)+.19*np.cos(101*ang+.41*r))
Q+=((.029+.054*q)*depth*.75)[...,None]*np.array([1.02,.71,.47])
edge=g(r-23.5,1.3)*(.86+.14*np.cos(ang+.5))
Q-=edge[...,None]*np.array([.032,.025,.020])
warm=s(14,-5.,dy)*g(r-17.8,3.7)*g(ang+.40,1.1)
Q+=warm[...,None]*np.array([.017,.010,.004])
# Small fairly neutral catchlight on the upper dome, separate low warm ring.
hi=.93*g(dx+4.75,1.90)*g(dy+7.25,1.65)+.61*g(dx+1.91,1.12)*g(dy+7.96,1.26)
Q+=(np.array([.96,.931,.854])-Q)*np.clip(hi,0,1)[...,None]
arc=.23*g(r-18.0,1.48)*g(ang-.86,.20)
Q+=(np.array([.865,.626,.39])-Q)*arc[...,None]
# Preserve unchanged outer scleral texels exactly.
gating=s(25.8,24.86,r)[...,None]
orig=a[::-1,:,:3]
P[:,:,:3]=orig+gating*(Q-orig)
img=bpy.data.images.new('KGR_R11_IrisWithDepth',width=256,height=256,alpha=True)
img.colorspace_settings.name='sRGB'
img.pixels.foreach_set(np.clip(P[::-1],0.,1.).astype(np.float32).ravel());img.update();img.file_format='PNG';img.pack()
node.image=img;m.name='KGR_R11_Globe'
print('R11 iris unchanged sclera, material scalars unchanged',img.name,img.packed_file.size)
bpy.context.view_layer.update()
