"""Transparent memory upper estimate from embedded images, not a GPU benchmark."""
from pathlib import Path
import io,json,sys
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_cloak_v11'))
from graft import read

def png_sizes(glb):
    d,b,h=read(glb)
    images=[]
    mats={p['material'] for m in d['meshes'] for p in m['primitives']}
    tx=set()
    def query(obj):
        for k,v in obj.items():
            if isinstance(v,dict):
                if k.endswith('Texture') and 'index' in v:tx.add(v['index'])
                else:query(v)
    for k in mats:query(d['materials'][k])
    active={d['textures'][i].get('source') for i in tx}
    for i,row in enumerate(d['images']):
        v=d['bufferViews'][row['bufferView']]
        off=v.get('byteOffset',0)
        with Image.open(io.BytesIO(b[off:off+v['byteLength']])) as im:
            w,h_=im.size
        images.append({'name':row.get('name',''), 'size':[w,h_], 'packed_bytes':v['byteLength'],
                       'RGBA8_base_bytes':4*w*h_, 'active_on_mesh':i in active})
    rgba=sum(i['RGBA8_base_bytes'] for i in images if i['active_on_mesh'])
    return {'sha256':h,'GLB_file_bytes':glb.stat().st_size,'total_embedded_images':len(images),
      'active_mesh_images':len(active),'RGBA8_active_base_MiB':rgba/2**20,
      'RGBA8_active_with_mips_estimated_MiB':rgba*4/3/2**20,
      'note':'Uncompressed RGBA8 upper estimate for referenced image slots. Does not estimate the real engine VRAM allocation, deduplication of content or block compression.',
      'images':images}
r,n,out=map(Path,sys.argv[1:])
out.write_text(json.dumps({'baseline':png_sizes(r),'candidate':png_sizes(n)},indent=2)+'\n')
