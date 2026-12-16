"""Read-only decoded texture contract for Kagari R17. Requires Pillow + NumPy."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from transfer import R16, chunk, read


def compare(source, candidate):
    a,b,old=read(Path(source))
    c,d,digest=read(Path(candidate))
    assert old==R16 and len(c['images'])==41 and len(a['images'])==40
    assert len(c['textures'])==41 and c['textures'][:40]==a['textures']
    assert c['textures'][40]=={'source':40,'sampler':0}
    assert len(a['materials'])==len(c['materials'])==54

    def png(table,raw,j):
        image=table['images'][j]
        return chunk(table,raw,image['bufferView'])

    def rgba(payload):
        return np.asarray(Image.open(BytesIO(payload)).convert('RGBA'))

    changed={}
    for i in range(40):
        first=png(a,b,i)
        second=png(c,d,i)
        if first==second:
            assert a['images'][i]==c['images'][i]
            continue
        left,right=rgba(first),rgba(second)
        assert left.shape==right.shape
        mask=(left!=right).any(axis=-1)
        assert mask.any()
        rec={'name':c['images'][i]['name'],'pixels':int(mask.sum()),
             'size_wh':list(reversed(left.shape[:2])),'sha256':sha256(second).hexdigest()}
        if i in (25,26):
            y,x=np.where(mask)
            assert x.min()>=167 and x.max()<596 and y.min()>=305 and y.max()<638
            rec['bbox_xy_inclusive']=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
        if i in (32,33,34):
            # glTF image coordinates are top-down, Blender's unflipped UV is bottom-up.
            tiles=mask[::-1].reshape(4,160,4,160).any(axis=(1,3)).ravel()
            ids=np.flatnonzero(tiles).tolist()
            assert set(ids)<={0,1,2,9}
            rec['changed_blender_tiles']=ids
        changed[i]=rec
    assert set(changed)=={6,8,11,15,16,23,25,26,32,33,34,36}
    for idx in (40,41,42):
        oldmat,newmat=({k:v for k,v in table['materials'][idx].items() if k!='name'} for table in (a,c))
        assert oldmat==newmat
    tex=png(c,d,40)
    orm=rgba(tex)
    assert orm.shape==(512,512,4) and (orm[:,:,0]==255).all()
    assert (orm[:,:,2]==0).all() and (orm[:,:,3]==255).all()
    g=orm[:,:,1]
    y,x=np.where(g!=170)
    assert g.min()==170 and g.max()==243
    assert x.min()>=42 and x.max()<150 and y.min()>=76 and y.max()<160
    mat=c['materials'][31]['pbrMetallicRoughness']
    assert mat['metallicFactor']==0 and mat['metallicRoughnessTexture']['index']==40
    factor=mat['roughnessFactor']
    inherited=a['materials'][31]['pbrMetallicRoughness']['roughnessFactor']
    assert abs(170./255.*factor-inherited)<1e-7
    return {'source_sha256':old,'candidate_sha256':digest,'replaced':changed,
            'added':{'name':c['images'][40]['name'],'sha256':sha256(tex).hexdigest(),
                     'png_bytes':len(tex),'bbox_xy_inclusive':[int(x.min()),int(y.min()),int(x.max()),int(y.max())],
                     'active_pixels':len(x),'outside_roughness':170./255.*factor,
                     'inherited_roughness':inherited,'peak_roughness':int(g.max())/255.*factor}}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Do not disable assertions')
    receipt=compare(*sys.argv[1:3])
    Path(sys.argv[3]).write_text(json.dumps(receipt,indent=2)+'\n')
    print('R17_ATLAS',receipt['candidate_sha256'],receipt['added'])
