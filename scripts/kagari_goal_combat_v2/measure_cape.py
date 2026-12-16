"""Obj-space cape side-profile measurement, fixed exact sagittal camera."""
import math,json,sys
from pathlib import Path
import bpy,numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_goal_combat'))
from author import stage

Y=(-.35,2.10);Z=(-.35,1.98);DX=.002
ny=round((Y[1]-Y[0])/DX);nz=round((Z[1]-Z[0])/DX)

def measure(mesh,data):
    src=np.asarray(data)[:,[1,2]]
    img=np.zeros((nz,ny),dtype=bool)
    rr=(src-np.asarray((Y[0],Z[0])))/DX
    for f in mesh.loop_triangles:
        t=rr[list(f.vertices)]
        ai,aj=np.maximum(0,np.floor(t.min(axis=0)).astype(int))
        bi,bj=np.minimum((ny,nz),np.ceil(t.max(axis=0)).astype(int))
        if ai>=bi or aj>=bj:continue
        i,j=np.meshgrid(np.arange(ai,bi)+.5,np.arange(aj,bj)+.5)
        z=[]
        for a,b in zip(t,np.roll(t,-1,axis=0)):
            e=b-a
            z.append(e[0]*(j-a[1])-e[1]*(i-a[0]))
        img[aj:bj,ai:bi]|=(z[0]>=0)&(z[1]>=0)&(z[2]>=0)|(z[0]<=0)&(z[1]<=0)&(z[2]<=0)
    end_y=(ny-1-np.flatnonzero(img.any(axis=0)[::-1])[0])*DX+Y[0]
    maxz=(np.flatnonzero(img.any(axis=1))[-1])*DX+Z[0]
    minz=(np.flatnonzero(img.any(axis=1))[0])*DX+Z[0]
    common_y=np.arange(ny)*DX+Y[0] 
    region=img[:,(common_y>.61)&(common_y<1.12)]
    return dict(area_m2=float(img.sum()*DX**2),
               mid_tail_area_m2=float(region.sum()*DX**2),
               mid_tail_max_occupied_height_m=float(region.sum(axis=0).max()*DX),
               mid_tail_mean_occupied_height_m=float(region.sum(axis=0).mean()*DX),
               max_y_m=float(end_y),height_m=[float(minz),float(maxz)])

def model(filename):
    bpy.ops.wm.open_mainfile(filepath=str(filename))
    arm=bpy.data.objects['Armature'];cape=bpy.data.objects['K_Cape']
    sc=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    results={}
    for f in (2,5,8,11,14,17):
        stage(arm,cape,'Sprint_Loop',f)
        ev=cape.evaluated_get(dg)
        me=ev.to_mesh()
        me.calc_loop_triangles()
        results[str(f)]=measure(me,[tuple(ev.matrix_world@v.co)for v in me.vertices])
        ev.to_mesh_clear()
    return results

if __name__=='__main__':
    out,*fs=map(Path,sys.argv[sys.argv.index('--')+1:])
    r={x.parent.name:model(x.resolve())for x in fs}
    out.write_text(json.dumps({'plot':'Orthographic +/-X, no body occlusion clipped into this ruler','step_m':DX,'result':r},indent=2)+'\n')
    for k,v in r.items():print(k,v['8'])
