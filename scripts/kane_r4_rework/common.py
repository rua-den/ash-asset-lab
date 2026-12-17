"""R4 lab sculpt helpers; fixed metrics in rest mesh space (x=right, -y=front, z=up)."""
import bpy,sys,numpy as np,json,hashlib
from pathlib import Path
def getcoords(collection):
    a=np.empty(len(collection)*3,dtype=np.float32);collection.foreach_get('co',a);return a.reshape(-1,3)
def base(o):
    keys=o.data.shape_keys
    return getcoords(keys.key_blocks[0].data if keys else o.data.vertices)
def apply(o,delta):
    """Transport every expression with the same rest-surface displacement, not by replacing morphs."""
    if not np.isfinite(delta).all():raise ValueError('Non-finite')
    data=o.data;keys=data.shape_keys
    if keys:
        old=[getcoords(k.data) for k in keys.key_blocks]
        for k,a in zip(keys.key_blocks,old):k.data.foreach_set('co',np.ascontiguousarray(a+delta,dtype='f4').ravel()); 
        data.vertices.foreach_set('co',np.ascontiguousarray(old[0]+delta,dtype='f4').ravel())
    else:
        data.vertices.foreach_set('co',np.ascontiguousarray(base(o)+delta,dtype='f4').ravel())
    data.update()
def sm(a,b,x):
    u=np.clip((x-a)/(b-a),0.,1.);return u*u*(3.-2.*u)
def g(x,c,w):return np.exp(-.5*((x-c)/w)**2)
def image_uv(o,name,coords):
    uv=o.data.uv_layers.get(name) or o.data.uv_layers.new(name=name)
    indices=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get('vertex_index',indices)
    uv.data.foreach_set('uv',np.ascontiguousarray(coords[indices],dtype='f4').ravel())
def attr(o,name,v):
    a=o.data.attributes.get(name) or o.data.attributes.new(name,'FLOAT','POINT')
    a.data.foreach_set('value',np.ascontiguousarray(v,dtype='f4').ravel())
def modstats(delta):
    d=np.linalg.norm(delta,axis=1);return {'verts':len(d),'changed_gt_0.1mm':int(np.sum(d>.0001)),'max_mm':round(float(d.max())*1000,4),'rms_mm':round(float(np.sqrt(np.mean(d**2)))*1000,4)}
def finish(root,name,report,goal='Kane-R3-Portrait.png'):
    (root/'delivery').mkdir(parents=True,exist_ok=True);(root/'work').mkdir(parents=True,exist_ok=True)
    # The source has a genuine split Image Editor and 3D View. Keep the curated loaded UI, switch exact goal there.
    for ar in [a for screen in bpy.data.workspaces['04 Compare'].screens for a in screen.areas if a.type=='IMAGE_EDITOR']:
        ar.spaces.active.image=bpy.data.images[goal]
    bpy.context.scene['Rework milestone']=name
    bpy.context.preferences.filepaths.save_version=0
    path=root/'delivery'/('Kane-R4-'+name+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    report.update(engine=bpy.app.version_string,blend_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
    (root/'work'/('stage-'+name+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
