"""R16 linen coloration and reduced visual elbow break.
Apply only in live Blender MCP from exact g15c ecd6334f... . No change to any
vertex, face, UV, shared skin atlas, finger, pose, weights or animation.
"""
import bpy,numpy as np
from math import tau
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
m=bpy.data.objects['K_Wraps'].data
a=bpy.data.objects['Armature']
assert len(m.vertices)==4696 and len(m.polygons)==4180 and len(m.materials)==7 and not m.shape_keys
assert len(a.data.bones)==65 and len(a.animation_data.nla_tracks)==53
def S(x,v0,v1):
 s=np.clip((x-v0)/(v1-v0),0.,1.)
 return s*s*(3.-2.*s)
def g(x,w):return np.exp(-(x/w)**2)
for slot,kind in ((3,'Fold'),(4,'Linen')):
 mat=m.materials[slot]
 assert mat.name=='KGR_R12_'+kind and mat.users==1
 n=next(q for q in mat.node_tree.nodes if q.type=='TEX_IMAGE' and q.image)
 old=n.image
 assert old.name=='KGR_R13_Bound_'+kind and old.users==1
 W,H=old.size[:];assert (W,H)==(320,448)
 data=np.empty(W*H*4,dtype='f');old.pixels.foreach_get(data);data=data.reshape(H,W,4)
 y,x=np.mgrid[:H,:W].astype('f')
 t=tau*((y+.5)/H-.5);mm=390.+218.*(x+.5)/W
 # Pull the visual linen edge toward the elbow, but leave an intentional,
 # muted crescent of warm skin. The effect is in the two artwork channels.
 proximal=S(mm,415.,426.)*S(mm,457.,441.)
 sh=(9.3+1.14*np.sin(t+.38)+.59*np.cos(2.*t+.12))*proximal
 x2=np.clip(x+sh*W/218.,0.,W-1.)
 i=np.floor(x2).astype(int);j=np.minimum(i+1,W-1)
 u=(x2-i)[...,None]
 ix=y.astype(int);data2=data[ix,i,:]*(1.-u)+data[ix,j,:]*u
 cl=S(mm+sh,434.0+3.1*np.cos(t+.27),442.7+3.0*np.cos(t+.27))
 # Keep R13's seam cover exact, not oilier or more dimensional.
 wet=S(mm,581.,573.)
 # Soft crease shadows follow the sleeve bias; keep apparent roll depth
 # localized on the belly and avoid a uniform halo along the bicep.
 axial=S(mm,438.,452.)*S(mm,574.,553.)
 valley=.55*g(np.sin(t+.43)-.65,.38)+.45*g(np.cos(t-.55)+.62,.33)
 thread=np.sin(.161*x+.179*y)+.36*np.sin(.274*x-.473*y)
 gray=np.array([.902,.922,.942],'f')
 edge=.962-.046*(1.-cl)*S(mm,432.,420.)
 contact=1.-.048*g(mm-414.8-2.2*np.sin(t),5.6)*(1.-cl)
 v1=(1.-((.052*valley+.016*thread)*axial)*cl)
 fg=gray[None,None,:]*(edge*contact*v1)[...,None]
 f=1.+(fg-1.)*(cl*wet)[...,None]
 skin=1.+(np.array([.935,.977,1.024])*(1.-.143*g(mm-417.0-.9*np.sin(t),6.2))[...,None]-1.)*((1.-cl)*wet)[...,None]
 data2[:,:,:3]*=f*skin
 data2=np.clip(data2,0.,1.)
 out=bpy.data.images.new('KGR_R16_MottledLinen_'+kind,W,H,alpha=False,float_buffer=False)
 out.colorspace_settings.name='sRGB'
 out.pixels.foreach_set(data2.astype('f').ravel());out.update();out.pack()
 n.image=out;mat.node_tree.nodes.active=n
 print('R16 before/after exclusive images',old.name,old.packed_file.size,out.name,out.packed_file.size)
 if old.users==0:bpy.data.images.remove(old)
bpy.context.view_layer.update()
print('R16 linen color only, bound cuff and shared skin atlas untouched.')
