"""Kagari R13 finishing: wrist binding / elbow textile, cord gauge and glove finish.
Live Blender MCP only. Intended input: exact g12e 83b8cc7003ae4a39c23543dc946f62440d13827a6aa478f6209884e66290a614.
No positions, morph targets, UVs, geometry, skin, bind or animation changes.
"""
import bpy,numpy as np
from math import tau
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
O=bpy.data.objects
expected={'K_Wraps':(None,4180,7),'K_Gloves':(2951,3362,3),'K_TunicPanels':(1037,1024,4),'K_Tailoring':(831,864,4)}
for name,(v,p,m) in expected.items():
 o=O[name];assert(not v or len(o.data.vertices)==v) and len(o.data.polygons)==p and len(o.data.materials)==m,(name,len(o.data.polygons),len(o.data.materials))
 assert not o.data.shape_keys
A=O['Armature']
assert len(A.data.bones)==65 and len(A.animation_data.nla_tracks)==53
def S(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)
def G(d,w):return np.exp(-(d/w)**2)
wr=O['K_Wraps'].data
for slot,kind in ((3,'Fold'),(4,'Linen')):
 mat=wr.materials[slot]
 assert mat.name=='KGR_R12_'+kind and mat.users==1,(mat.name,mat.users)
 tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)
 old=tex.image;W,H=old.size[:]
 assert (W,H)==(320,448) and old.name=='KGR_R12_Sleeve_'+kind and old.users==1,(old.name,old.users)
 a=np.empty(W*H*4,dtype='f');old.pixels.foreach_get(a);a=a.reshape(H,W,4)
 y,x=np.mgrid[:H,:W].astype('f')
 t=tau*((y+.5)/H-.5);mm=390.+218.*(x+.5)/W
 # Take the existing spiral about 4.8 mm up the elbow at its lower cut. Keep
 # the warm insert asymmetry and fabric grain of the frozen R12 forearm.
 fadeLo=S(424.,436.,mm)*S(462.,447.,mm)
 offset=4.8*fadeLo*(.92+.08*np.sin(t+.31))
 x2=np.clip(x+offset*W/218.,0,W-1.)
 i=np.floor(x2).astype(int);j=np.minimum(i+1,W-1);w=(x2-i)[...,None]
 base=a[y.astype(int),i,:]*(1.-w)+a[y.astype(int),j,:]*w
 # Keep the shaded insertion understated where it sits next to wool.
 tangent=mm-(415.3+1.8*np.sin(t+.24)+.7*np.sin(t*2.+.3))
 rim=G(tangent,5.7)*S(428.,423.,mm)
 v=np.cos(t+.2)*.12+.86
 warm=(1.-.17*rim*v)[...,None]*(1.-.057*rim[...,None]*np.array([1.,.20,-.05]))
 base[:,:,:3]*=warm
 # Bound distal cloth by a 7–10 mm dark earth-tinted ring. The value-matched
 # seam spans the existing cuff overlaps: no hand, pouch or cape moves.
 lip=587.6+1.6*np.cos(t+.27)+1.02*np.sin(2.*t-.42)
 d=mm-lip
 fold=S(-1.8,1.5,d)
 grain=(.020*np.sin(x*2.5+y*.68)+.013*np.sin(y*2.15-x*.51)+.012*np.sin(x*.23+y*.184))
 bind_rgb=np.array((49.,36.,30.) if slot==4 else (45.,32.,28.))/255.
 bind=bind_rgb[None,None,:]*(1.+4.4*grain+.16*G(d-1.75,1.22)-.21*G(d-.02,1.08)+.12*np.cos(t+.65))[...,None]
 tape=S(-1.2,.65,d)*G(d-.78,1.24)
 stitch=G(d-2.75,.61)*S(.12,.56,np.cos(21.*t+.22))
 bind=bind*(1.-.21*tape[...,None])+(stitch*.22)[...,None]*np.array([.267,.165,.105])
 base[:,:,:3]=np.clip(base[:,:,:3]*(1.-fold[...,None])+bind*fold[...,None],0.,1.)
 im=bpy.data.images.new('KGR_R13_Bound_'+kind,W,H,alpha=False,float_buffer=False)
 im.colorspace_settings.name='sRGB';im.pixels.foreach_set(base.astype('f').ravel());im.update();im.pack()
 tex.image=im;mat.node_tree.nodes.active=tex
 print('R13 in-place fabric asset',kind,old.name,im.name,im.packed_file.size)
 # Old Blender-only disconnected datablocks are not used or published.
 if old.users==0:bpy.data.images.remove(old)
# Clone only existing textile/material parameters; no new texture channels.
# Values in Blender linear RGB (the engine reads the glTF equivalents).
changes={
 'K_Gloves':{
   0:('GloveHide',None,.688,.30,None),1:('GloveBrass',(.253,.111,.050),.575,None,.39),
   2:('GloveBinding',None,.572,.27,None)},
 'K_Wraps':{
   1:('GloveHide',None,.688,.30,None),5:('GloveBinding',None,.572,.27,None)},
 'K_Tailoring':{
   0:('RecessThread',(.038,.0165,.0137),.822,.24,None),
   1:('GarnetThread',(.101,.0305,.021),.805,.25,None),
   2:('CopperSkein',(.122,.057,.0365),.743,.24,None),
   3:('ChestPlacket',None,.738,.27,None)},
 'K_TunicPanels':{
   0:('PanelGroove',(.039,.0215,.018),.810,.26,None),
   1:('CopperSkein',(.122,.057,.0365),.743,.24,None),
   2:('PanelFold',None,.844,.26,None),3:('PanelEdge',None,.703,.27,None)}
}
cache={}
for name,sub in changes.items():
 md=O[name].data
 for k,(label,rgb,rough,sp,metal) in sub.items():
  nn='KGR_R13_'+label
  if nn in cache:md.materials[k]=cache[nn];continue
  m=md.materials[k].copy();m.name=nn
  p=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
  if rgb is not None:
   assert not p.inputs['Base Color'].is_linked
   p.inputs['Base Color'].default_value=(*rgb,1.)
  p.inputs['Roughness'].default_value=rough
  if sp is not None:p.inputs['Specular IOR Level'].default_value=sp
  if metal is not None:p.inputs['Metallic'].default_value=metal
  cache[nn]=m;md.materials[k]=m
bpy.context.view_layer.update()
print('R13 bound textile and shirt finish; geometry and rig untouched', [(n,list(c.keys()))for n,c in changes.items()])
