import bpy,numpy as np,sys,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv=sys.argv[sys.argv.index('--')+1:];D=Path(argv[0]);lab=argv[1]
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import base
s=bpy.context.scene;C=s.camera
print('VERSION',bpy.app.version_string,'CASES',len(bpy.data.actions),s.get('Rework milestone'))
for im in bpy.data.images:
    if im.name.startswith("Kane-R3-") and im.packed_file:
        (D/'goal'/im.name).write_bytes(im.packed_file.data)
    if im.name.startswith(("OWNER DETAIL","INFERRED | ","OWNER HAIR","OWNER | ")):
        print('AID',im.name,im.size[:],bool(im.packed_file))
arr={};obj={}
for o in s.objects:
    if o.type!='MESH' or not o.name[:2].isdigit():continue
    if not any(m.type=='ARMATURE' for m in o.modifiers):continue
    a=base(o);o.data.calc_loop_triangles();tr=np.empty(3*len(o.data.loop_triangles),np.int32);o.data.loop_triangles.foreach_get('vertices',tr);tr=tr.reshape(-1,3)
    E=np.empty(2*len(o.data.edges),np.int32);o.data.edges.foreach_get('vertices',E)
    mats=[m.name if m else '' for m in o.data.materials]
    obj[o.name]={'box':[a.min(0).tolist(),a.max(0).tolist()],'verts':len(a),'triangles':len(tr),'mats':mats,'groups':[g.name for g in o.vertex_groups],'matrix':[list(v) for v in o.matrix_world]}
    corners=np.empty(len(o.data.loops),dtype='i4');o.data.loops.foreach_get('vertex_index',corners)
    loops_start=np.empty(len(o.data.polygons),dtype='i4');o.data.polygons.foreach_get('loop_start',loops_start)
    arr[o.name+'#poly_corners']=corners;arr[o.name+'#poly_starts']=loops_start
    arr[o.name]=a;arr[o.name+'#tri']=tr;arr[o.name+'#edge']=E.reshape(-1,2);f=np.empty(len(o.data.loop_triangles),dtype='i4');o.data.loop_triangles.foreach_get('material_index',f);arr[o.name+'#mat']=f
    if o.name.startswith(('16','17','18','19','20')):
      for k in ['RW.Front.w','RW.Side.w','RW.Hair.F','RW.Hair.S','RW.Hair.Back','RW.Temple.Clean','RW.Ear.Exclusive','RW.Hair.SideClean']:
        x=o.data.attributes.get(k)
        if x:
          v=np.empty(len(x.data),'f4');x.data.foreach_get('value',v);arr[o.name+'@'+k]=v
cams={}
for c in s.objects:
    if not c.name.startswith(('RW Goal | ','RW Goal detail','RW Inferred | ','RW Study | ')) or c.type!='CAMERA':continue
    s.camera=c;m=c.data.background_images[0];aspect=(m.image.size[0]/m.image.size[1]);s.render.resolution_x=512;s.render.resolution_y=round(512/aspect)
    x=world_to_camera_view(s,c,Vector((0,0,0)))
    mat=[list(world_to_camera_view(s,c,Vector(v))-x) for v in [(1,0,0),(0,1,0),(0,0,1)]]
    cams[c.name]={'image':m.image.name,'opacity':m.alpha,'ortho':c.data.ortho_scale,'position':list(c.location),'origin':list(x),'basis':mat,'aspect':aspect,'active':c==C}
    if m.image.name.startswith("OWNER DETAIL"):
        (D/'work/Owner-BodyBack-HeadCrop.png').write_bytes(m.image.packed_file.data)
for n in bpy.data.materials:
 if n.node_tree and any(k in n.name.lower() for k in ['complexion','hair','iris','bronze','steel','cloth','brow','scarf','garnet']):
  print('MATERIAL',n.name,[x.name for x in n.node_tree.nodes if x.type in ['BSDF_PRINCIPLED','TEX_IMAGE','MIX_RGB','OUTPUT_MATERIAL']][:25])
np.savez_compressed(D/'work'/('probe-'+lab+'.npz'),**arr)
(D/'work'/('probe-'+lab+'.json')).write_text(json.dumps({'objects':obj,'cameras':cams},indent=2))
print('PROBED',len(obj),'skinned meshes;',len(cams),'registered cameras; found',len(list((D/'goal').glob('*.png'))),'owner files')
