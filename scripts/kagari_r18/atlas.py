"""Read-only decoded texture contract for Kagari R18. Requires Pillow + NumPy."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from transfer import R17, chunk, read


def compare(source, candidate):
    a,b,old=read(Path(source))
    c,d,digest=read(Path(candidate))
    assert old==R17 and len(c['images'])==41 and len(a['images'])==41
    assert len(c['textures'])==41 and c['textures']==a['textures']
    assert c['textures'][40]=={'source':40,'sampler':0}
    assert len(a['materials'])==len(c['materials'])==54

    def png(table,raw,j):
        image=table['images'][j]
        return chunk(table,raw,image['bufferView'])

    def rgba(payload):
        return np.asarray(Image.open(BytesIO(payload)).convert('RGBA'))

    changed={}
    for i in range(41):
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
            assert x.min()>=164 and x.max()<590 and y.min()>=316 and y.max()<521
            rec['bbox_xy_inclusive']=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
        if i==1:
            y,x=np.where(mask)
            radius=np.hypot(x-126.8,y-127.7)
            assert radius.min()>7.6 and radius.max()<24.8
            rec['radial_bounds_px']=[float(radius.min()),float(radius.max())]
        changed[i]=rec
    assert set(changed)=={1,25,26}
    for idx in range(54):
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
    assert png(a,b,40)==tex
    return {'source_sha256':old,'candidate_sha256':digest,'replaced':changed,
            'portrait_roughness_preserved':sha256(tex).hexdigest(),
            'outside_roughness':170./255.*factor,
            'peak_roughness':int(g.max())/255.*factor}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Do not disable assertions')
    receipt=compare(*sys.argv[1:3])
    Path(sys.argv[3]).write_text(json.dumps(receipt,indent=2)+'\n')
    print('R18_ATLAS',receipt['candidate_sha256'],receipt['portrait_roughness_preserved'])
