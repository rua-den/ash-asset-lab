"""Kagari R32 / R31 data access and front registration from the Asset Lab sculpt tool."""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates
from scipy.sparse import coo_matrix

GOAL = (Path(__file__).resolve().parents[2] / "docs/art/characters/kagari"
        / "reference-v1.2/03_Details/01_Face_Hood_Clasp.png")
EXPECTED = "8a33c8813ef0c7184da5f61983da4141376d7bcb67ddd04fc59f04e7c89eb0d4"


def build(source, output):
    """Edit the R31 mesh and texture buffers in memory."""
    src = source.read_bytes()
    if hashlib.sha256(src).hexdigest() != EXPECTED:
        raise ValueError('Unexpected source hash')
    n = struct.unpack_from('<I', src, 12)[0]
    g = json.loads(src[20:20 + n])
    bin0 = src[28 + n:]
    buf = bytearray(bin0)

    def get(i):
        a = g['accessors'][i]
        v = g['bufferViews'][a['bufferView']]
        d = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1', 5122: '<i2'}[a['componentType']]
        m = dict(VEC3=3, VEC4=4, SCALAR=1, VEC2=2, MAT4=16)[a['type']]
        return np.ndarray((a['count'], m), dtype=d, buffer=buf, offset=v.get('byteOffset', 0) + a.get('byteOffset', 0), strides=(v.get('byteStride', np.dtype(d).itemsize * m), np.dtype(d).itemsize)).copy()

    def img(i):
        v = g['bufferViews'][g['images'][i]['bufferView']]
        o = v.get('byteOffset', 0)
        return Image.open(io.BytesIO(buf[o:o + v['byteLength']]))
    meshes = g['meshes']
    mats = g['materials']

    def attrs(m, j=0):
        p = meshes[m]['primitives'][j]
        return (get(p['attributes']['POSITION']), get(p['indices']).reshape(-1, 3), get(p['attributes']['TEXCOORD_0']))

    def putraw(b, target=None):
        buf.extend(bytes(-len(buf) % 4))
        o = len(buf)
        buf.extend(b)
        v = {'buffer': 0, 'byteOffset': o, 'byteLength': len(b)}
        if target:
            v['target'] = target
        g['bufferViews'].append(v)
        return len(g['bufferViews']) - 1

    def put(a, idx=None, box=False, indices=False):
        a = np.ascontiguousarray(a)
        a = a.reshape(-1, 1) if indices else a
        if idx == None:
            idx = len(g['accessors'])
            g['accessors'].append({})
        ac = g['accessors'][idx]
        ac['bufferView'] = putraw(a.tobytes(), 34963 if indices else 34962)
        ac.pop('byteOffset', None)
        ac['type'] = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[a.shape[1]]
        ac['count'] = len(a)
        ac['componentType'] = {np.dtype('float32'): 5126, np.dtype('uint32'): 5125, np.dtype('uint16'): 5123, np.dtype('uint8'): 5121}[a.dtype]
        if box or 'max' in ac:
            ac['min'] = a.min(0).tolist()
            ac['max'] = a.max(0).tolist()
        return idx

    def update(m, k, a, j=0):
        p = meshes[m]['primitives'][j]
        i = p['attributes'][k]
        put(a.astype(get(i).dtype), i, k == 'POSITION')

    def pic(i, pixels, label):
        if isinstance(pixels, np.ndarray):
            pixels = Image.fromarray(np.uint8(np.clip(pixels, 0, 255)))
        bio = io.BytesIO()
        pixels.save(bio, format='PNG', compress_level=3)
        g['images'][i] = {'name': 'R32_' + label, 'bufferView': putraw(bio.getvalue()), 'mimeType': 'image/png'}

    def norm(a):
        return a / np.maximum(1e-13, np.linalg.norm(a, axis=-1, keepdims=True))

    def normals(v, t, old=None, weld=True):
        if weld:
            ix = np.unique(np.round(v * 1000000.0).astype('int32'), axis=0, return_inverse=True)[1].ravel()
        else:
            ix = np.arange(len(v))
        a, b, c = v[t].transpose(1, 0, 2)
        cr = np.cross(b - a, c - a)
        acc = np.zeros_like(v, dtype=float)
        for j in range(3):
            l = norm(v[t[:, (j + 1) % 3]] - v[t[:, j]])
            r = norm(v[t[:, (j + 2) % 3]] - v[t[:, j]])
            np.add.at(acc, ix[t[:, j]], norm(cr) * np.arccos((l * r).sum(1).clip(-1, 1))[:, None])
        nn = norm(acc[ix])
        z = np.linalg.norm(nn, axis=1) < 0.01
        if old is not None:
            nn[z] = old[z]
        else:
            nn[z] = [0, 1, 0]
        return nn

    def write(dest):
        # Keep the original accessor numbering, animations, inverse binds and all motion payloads.
        used = {a['bufferView'] for a in g['accessors'] if 'bufferView' in a} | {im['bufferView'] for im in g['images']}
        for a in g['accessors']:
            if 'sparse' in a:
                used.update((a['sparse'][k]['bufferView'] for k in ('indices', 'values')))
        views = []
        nb = bytearray()
        ids = {}
        for i in sorted(used):
            o = g['bufferViews'][i].copy()
            s = o.get('byteOffset', 0)
            nb.extend(bytes(-len(nb) % 4))
            o['byteOffset'] = len(nb)
            nb.extend(buf[s:s + o['byteLength']])
            ids[i] = len(views)
            views.append(o)
        for a in g['accessors'] + g['images']:
            if 'bufferView' in a:
                a['bufferView'] = ids[a['bufferView']]
            if 'sparse' in a:
                for k in ('indices', 'values'):
                    field = a['sparse'][k]
                    field['bufferView'] = ids[field['bufferView']]
        g['bufferViews'] = views
        g['buffers'][0]['byteLength'] = len(nb)
        g['asset']['generator'] = 'ASH Asset Lab / Kagari R32 study / R31 e664a93'
        j = json.dumps(g, separators=(',', ':'), allow_nan=False).encode()
        j += b' ' * (-len(j) % 4)
        nb += bytes(-len(nb) % 4)
        Path(dest).write_bytes(struct.pack('<4s4I', b'glTF', 2, 28 + len(j) + len(nb), len(j), 1313821514) + j + struct.pack('<I4s', len(nb), b'BIN\x00') + nb)

    def sm(l, h, x):
        t = np.clip((x - l) / (h - l), 0.0, 1.0)
        return t * t * (3 - 2 * t)

    def e(x, w=1.0):
        return np.exp(-(x / w) ** 2)

    def relax(v, t):
        idx = np.unique(np.round(v * 1000000.0), axis=0, return_inverse=True)[1].ravel()
        j = idx[t.ravel()]
        k = idx[t[:, [1, 2, 0]].ravel()]
        a = coo_matrix((np.ones(len(j)), (j, k)), shape=(len(v), len(v))).tocsr()
        a = a + a.T
        a.data[:] = 1
        count = a.sum(axis=1).A.ravel().clip(1)

        def smooth(b):
            u = np.zeros_like(b)
            np.add.at(u, idx, b)
            u /= np.bincount(idx, minlength=len(v)).clip(1)[:, None]
            return (a @ u / count[:, None])[idx]
        return smooth

    def patch(i, d):
        return np.array(img(i).convert('RGB'), dtype=d)

    def sample(d, x, y):
        return np.stack([map_coordinates(d[:, :, k], [y, x], order=1, mode='nearest') for k in range(3)], axis=-1)

    def scalar(s):
        return np.asarray(s)[..., None]

    def screen(v):
        x, y, z = v.T * 1000.0
        k = 1120 * 1420 / 437 / (1476 - z)
        return np.column_stack([x * k / 1.063 + 395, ((1596 - y) * k + 154) / 1.063 + 371])
    iris = [[314.9, 369.65], [474.65, 369.65]]

    def coords(m):
        v, t, u = attrs(m)
        n = get(meshes[m]['primitives'][0]['attributes']['NORMAL'])
        return (v, t, u, n)

    def uvfield(v, t, uv, box, size):
        # Rasterise a 3D surface into its own UV chart, storing coordinates on the reference plane.
        x0, y0, x1, y1 = box
        yy, xx = np.mgrid[y0:y1, x0:x1].astype('f')
        s = screen(v)
        sc = s[t]
        gr = uv[t] * size - [x0 + 0.5, y0 + 0.5]
        a, b, c = gr.transpose(1, 0, 2)
        l1 = b - a
        l2 = c - a
        d = l1[:, 0] * l2[:, 1] - l1[:, 1] * l2[:, 0]
        mxx = np.ceil(gr.max(1)).astype(int) + 1
        low = np.floor(gr.min(1)).astype(int)
        h, w = yy.shape
        arr = np.zeros((h, w, 2), 'f')
        for j in np.flatnonzero((abs(d) > 1e-07) & (mxx[:, 0] > 0) & (mxx[:, 1] > 0) & (low[:, 0] < w) & (low[:, 1] < h)):
            left, top0 = np.maximum(0, low[j])
            right, bot = np.minimum(mxx[j], [w, h])
            dx = np.arange(left, right)[None, :] - a[j, 0]
            dy = np.arange(top0, bot)[:, None] - a[j, 1]
            q = (dx * l2[j, 1] - dy * l2[j, 0]) / d[j]
            r = (l1[j, 0] * dy - l1[j, 1] * dx) / d[j]
            hit = (q >= -0.0001) & (r >= -0.0001) & (q + r <= 1.0001)
            if not np.any(hit):
                continue
            region = arr[top0:bot, left:right]
            reg = sc[j]
            region[hit] = reg[0] + q[hit, None] * (reg[1] - reg[0]) + r[hit, None] * (reg[2] - reg[0])
        return (arr[:, :, 0], arr[:, :, 1])

    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source.resolve()),import_pack_images=True)
    ob=bpy.data.objects
    assert len(ob['Armature'].data.bones)==65 and len(bpy.data.actions)==53
    assert hashlib.sha256(GOAL.read_bytes()).hexdigest()=='e2d9cf1e223f30049abd7cd5125944d2d232748d0fe9d04cd5c946bc1eadb484'
    ref=np.array(Image.open(GOAL).convert('RGB'),dtype='f')
    rng=np.random.default_rng(31872)

    def brush(m,j,w,strength=0.0,iters=0):
        v,t,uv=attrs(m,j)
        nn=get(meshes[m]['primitives'][j]['attributes']['NORMAL'])
        # Work in Blender coordinates. Use a transient editable mesh with the exact runtime vertex indexing.
        data=bpy.data.meshes.new('Sculpt / '+str(m)+' / '+str(j))
        data.from_pydata(v[:,[0,2,1]]*[1,-1,1],[],t.tolist())
        data.vertices.foreach_set('co',np.ascontiguousarray(w[:,[0,2,1]]*[1,-1,1],dtype='f').ravel())
        data.update()
        a=np.empty((len(v),3),'f')
        data.vertices.foreach_get('co',a.ravel())
        w=a[:,[0,2,1]]*[1,1,-1]
        assert not data.validate(verbose=False)
        bpy.data.meshes.remove(data)
        update(m,'POSITION',w,j)
        if np.max(strength)>0:
            smooth=relax(w,t)
            new=normals(w,t,nn)
            for i in range(iters):
                new=norm(.58*new+.42*smooth(new))
            update(m,'NORMAL',norm(nn+scalar(strength)*(new-nn)),j)
        print('Stroke',meshes[m]['name'],j,int((np.linalg.norm(w-v,axis=-1)>1e-7).sum()))

    def spec(i,k):
        mats[i].setdefault('extensions',{}).setdefault('KHR_materials_specular',{})['specularFactor']=k

    def pigment(i,z):
        mats[i]['pbrMetallicRoughness']['baseColorFactor']=list(z)+[1.]

    def head():
        v,t,u,n=coords(21)
        X,Y=screen(v).T
        A=X-395
        B=abs(A)
        Z=v[:,2]*1000
        front=sm(34,68,Z)
        nose=e(A,36)*e(Y-452,45)
        wing=e(B-25,10)*e(Y-468,11)
        nostril=e(B-17,6.5)*e(Y-471.3,4.4)
        bridge=e(A,18)*e(Y-409,30)
        mouth=e(A,45)*e(Y-534,27)
        chin=e(A,76)*e(Y-606,29)
        eye=np.maximum(e(B-81,40)*e(Y-369,20),e(B-66,30)*e(Y-375,18))
        leftscar=e(A+129-.49*(443-Y),7)*e(Y-442,29)
        m=(1-sm(.05,.45,eye))*front
        z= (-2.95*nose + .76*wing - 1.38*nostril -1.35*bridge
            +.98*e(A,17)*e(Y-462,11)+.65*e(A,7)*e(Y-479,6)
            +1.38*mouth +1.22*e(A,36)*e(Y-545,10)+1.17*e(A,26)*e(Y-520,8)-.86*e(A,28)*e(Y-528,4.4)
            -.78*e(A,32)*e(Y-533,3.2)+1.04*e(A,43)*e(Y-580,19)
            +1.5*chin +1.05*e(B-98,41)*e(Y-457,49)-.14*leftscar)
        w=v.astype('d').copy()
        w[:,2]+=m*z*.001
        w[:,0]+=m*.001*np.sign(A)*(-.46*wing+.53*e(B-29,10)*e(Y-458,13)-.95*e(B-97,34)*e(Y-548,47)+.4*e(B-30,27)*e(Y-602,42))
        w[:,1]+=m*.001*(.7*nostril-.62*e(A,31)*e(Y-456,16)+.9*e(A,59)*e(Y-620,26)-.46*e(A,29)*e(Y-548,11))
        brush(21,0,w,np.clip((.7*e(A,50)*e(Y-456,45)+.58*mouth+.55*chin+.25*e(B-92,44)*e(Y-490,91))*m,0,.8),1)
        # Frontal reference registered on the UV surface. Keep sclera, hair and fabric out of the skin projection.
        d=patch(26,'f')
        rough=patch(40,'f')
        box=(75,630,1208,1832)
        x0,y0,x1,y1=box
        sl=np.s_[y0:y1,x0:x1]
        x,y=uvfield(w,t,u,box,2048)
        a=x-395
        b=abs(a)
        skin=d[sl]
        original=skin.copy()
        R=rough[sl][:,:,1]

        def paint(q,c):
            skin[:]+=scalar(q)*(np.asarray(c,dtype='f')-skin)

        def glaze(q,c):
            skin[:]+=scalar(q)*np.array(c,'f')
        sample0=sample(ref,x-.5,y-.5)
        fine=sample(ref-blur(ref,(1.5,1.5,0)),x-.5,y-.5)
        # Goal V1 carries one cheek wound. A tapered arc follows the cheek into the profile.
        scarX=260 + .0076*(y-465)**2 + .00003*(y-462)**4/10
        scdist=(x-scarX)/np.sqrt(1+(.0152*(y-465))**2)
        fade=sm(410,429,y)*sm(478,450,y)
        scar=e(scdist,4)*fade
        Bmask=sm(274,318,y)*sm(630,593,y)*sm(147,116,b)*sm(155-.55*np.maximum(0,y-503),126-.49*np.maximum(0,y-503),b)
        Bmask*=sm(280,397,y)+sm(397,280,y)*sm(139,90,b)
        eyes=sm(27,43,b)*sm(140,114,b)*sm(326,351,y)*sm(411,390,y)
        brows=sm(30,44,b)*sm(145,120,b)*sm(290,311,y)*sm(358,340,y)
        centre=sm(32,10,b)*sm(397,346,y)
        Bmask*=1-np.maximum.reduce([eyes,brows,centre])
        Bmask*=1-sm(120,149,b)*sm(440,387,y)
        Bmask*=1-sm(89,123,b)*sm(502,458,y)*sm(14,47,a)
        # Partial albedo reconstruction and microcontrast, allowing the surface normals to govern light.
        tone=sample0*[.90,.899,.90]+[12,9,7]
        area=e(a,46)*e(y-459,38)
        lip=sm(332,356,x)*sm(461,436,x)*sm(494,515,y)*sm(570,551,y)
        paint(Bmask*np.clip(.49+.24*area+.31*lip,0,.9),tone)
        # One sculpted wound only. Lift the light-facing bevel and taper the dark channel.
        glaze(Bmask*sm(-98,-118,a)*sm(480,454,y)*sm(400,420,y),[5,3,3])
        paint(sm(240,258,x)*sm(306,284,x)*sm(396,416,y)*sm(495,459,y)*.93,tone)
        glaze(e(x-265,11)*e(y-428,17),[-5,-6,-4])
        glaze(e(b-99,50)*e(y-436,45),[-4,-6,-5])
        glaze(e(a,17)*e(y-442,23),[-6,-5,-4])
        glaze(e(b-17,7.2)*e(y-471,3.75),[-13,-10,-9])
        glaze(e(a,27)*e(y-480,8),[8,6,5])
        glaze(e(b-49,11)*e(y-538,7.3),[9,5,4])
        glaze(e(a,33)*e(y-546,10),[8,3,3])
        glaze(e(a,24)*e(y-495,16),[-11,-9,-9])
        glaze(e(a,62)*e(y-602,30),[-7,-6,-4])
        glaze(e(b-80,34)*e(y-399,13),[-8,-6,-5])
        noise=blur(rng.normal(size=x.shape).astype('f'),.83)*2.9
        glaze(noise*Bmask,[2.45,2.03,1.7])
        skin[:]+=.5*scalar(Bmask)*fine.clip(-20,20)
        skin[:]=original+scalar(sm(268,300,y)*sm(640,626,y)*sm(165,142,b))*(skin-original)
        R[:]+=Bmask*(195-35*lip-13*area-14*e(b-102,49)*e(y-453,63)+6*noise-R)
        pic(26,d,'Portrait')
        pic(40,rough,'Skin_Roughness')
        spec(31,.25)
        mats[31]['name']='KGR_R32_Skin'
        mats[31]['normalTexture']['scale']=.53
        # Warmer limbal ring and a restrained studio reflection on each separately unwrapped iris.
        v,t,u,n=coords(1)
        tex=patch(1,'f')
        for j in range(2):
            subset=t[np.all((v[t,0]>0)==bool(j),axis=1)]
            xy=u.copy()
            xy[:,0]=xy[:,0]*2-j
            x,y=uvfield(v,subset,xy,(0,0,768,768),768)
            ix,iy=iris[j]
            x-=ix
            y-=iy
            r=np.hypot(x,y)
            q=tex[:,768*j:768*(j+1)]
            q[:]*=1-scalar(sm(16,14,r)*(.24+.11*sm(4,-8,y)))
            q[:]+=scalar(e(r-9,5)*e(y-6,7))*[4.5,1.9,.5]
            for dx,dy,rad,mul in [(-.8,-4.25,1.62,.92),(1.55,-4.5,1.13,.82),(-3.2,-5.2,.8,.88),(3.2,6,.72,.29)]:
                q[:]+=scalar(mul*e(x-dx,rad)*e(y-dy,rad)) * ([246,230,222]-q)
        pic(1,tex,'Smoky_chestnut')
        spec(1,.095)
        mats[1]['name']='KGR_R32_Chestnut'
        mats[1]['pbrMetallicRoughness']['roughnessFactor']=.23
    head()

    def brows():
        v,t,u,n=coords(0)
        x,y=screen(v).T
        A=abs(x-395)+395
        z=v[:,2]*1000
        w=v.astype('d').copy()
        idx=np.arange(len(v))
        brow=((idx>=115)&(idx<215))|((idx>=330)&(idx<430))
        dy=(4.9*e(A-435,34)+1.15*e(A-498,18)-1.1*e(A-475,17)+.20*(y-330))*brow
        dx=brow*(-1.8*e(A-430,21)-.85*e(A-516,12))
        w[:,1]-=dy*.0004
        w[:,0]+=np.sign(x-395)*dx*.000405
        # Soften the rectangular inner brow corners with tapered fibres in UV space.
        tex=patch(0,'f')
        Y,X=np.mgrid[:512,:512]/512.
        f=.5+.5*np.cos(196*Y-68*X+4.1*np.sin(10*X+1.1*Y)+12*Y*np.sin(5*X))
        weave=(.8*f+.2*rng.random(f.shape))**2
        tex+=scalar(sm(.51,.3,Y))*(np.array([8,5,4])+scalar(weave)*[16,13,10])
        tex+=scalar(sm(.20,.042,X)*sm(.5,.32,Y))*[8,6,5]
        tex+=scalar(sm(.72,.81,Y))*[4,2,2]
        pic(0,tex,'Brow_fibres')
        from mathutils.bvhtree import BVHTree
        eyepts,et,_=attrs(1)
        wall=BVHTree.FromPolygons(eyepts.tolist(),et.tolist(),all_triangles=True)
        old=w.copy()
        for iteration in range(10):
            contacts=BVHTree.FromPolygons(w.tolist(),t.tolist(),all_triangles=True).overlap(wall)
            if not contacts:
                break
            touched=np.unique(t[[k[0] for k in contacts]].ravel())
            for i in touched:
                hit=wall.ray_cast((float(w[i,0]),float(w[i,1]),.12),(0,0,-1),.09)[0]
                if hit is not None:
                    w[i,2]=max(w[i,2],hit[2]+.00013+.000065*iteration)
            # Convex globe may meet the centre of a long triangle between two clear endpoints.
            if iteration>=2:
                w[touched,2]+=.000065
        print('Lash contacts',len(contacts),'max advance (mm)',np.max(abs(w-old))*1000)
        brush(0,0,w)
        mats[0]['name']='KGR_R32_Brow_and_liner'
    brows()

    def rigid(m,j,v,t,n,u):
        p=meshes[m]['primitives'][j]
        # Head-bound primitives on this checkpoint are rigid. Retain their original joint and weight.
        for k,i in p['attributes'].items():
            if k in ['JOINTS_0','WEIGHTS_0']:
                a=get(i)
                assert np.all(a==a[0]) and int(get(p['attributes']['JOINTS_0'])[0,0])==6
                update(m,k,np.tile(a[:1],(len(v),1)),j)
            elif k.startswith('TEXCOORD_'):
                update(m,k,u,j)
            elif k=='POSITION':
                update(m,k,v,j)
            elif k=='NORMAL':
                update(m,k,n,j)
            else:raise ValueError(k)
        assert len(v)<65535
        put(np.array(t,dtype='uint16'),p['indices'],indices=True)

    def hair():
        v,t,u,n=coords(9)
        x,y=screen(v).T
        w=v.copy()
        z=v[:,2]*1000
        fringe=sm(73,92,z)*sm(146,201,y)*sm(390,356,y)
        fall=sm(206,350,y)
        # Compress individual locks across the brow, leaving the middle point just above the eyes.
        w[:,0]+=fringe*fall*(-.0055*e(x-435,34)+.0041*e(x-486,30)-.0018*e(x-278,26))
        w[:,1]+=fringe*fall*(.0025*e(x-451,26)-.0021*e(x-385,19)+.0026*e(x-309,28))
        w[:,2]-=fringe*.0031*e(y-316,63)
        w[:,0]+=np.sign(x-395)*sm(37,68,z)*sm(110,156,abs(x-395))*.0042*e(y-417,77)
        brush(9,0,w)
        # Short curved strands grow from the existing outer locks. Each strip follows its own centre line.
        points=[w]
        uvs=[u]
        ns=[n]
        tris=[t.astype(int)]
        base=len(v)
        for start in (8727,8868,9009,9150,9291,9432,9573,9630,9771,9912,10053,10194,10335,10476,10617,10758,10899,11040,11181,11322,11463,11604,11745,11886,12027,12168,12309):
            chain=w[start:start+42].reshape(14,3,3)
            if np.ptp(chain[:,1,1])<.035 or np.ptp(chain,axis=1).max()>.019:
                continue
            if np.min(np.diff(u[start:start+42:3,1]))<.02:
                continue
            mid=chain[6,1]
            for sec in range(10 if start<9432 else 6):
                ratio=rng.uniform(.04,.96)
                ctrl=(chain[:,0]*(1-2*ratio)+chain[:,1]*(2*ratio)) if ratio<.5 else (chain[:,2]*(2*ratio-1)+chain[:,1]*(2-2*ratio))
                widthvec=norm(chain[:,0]-chain[:,2])
                pitch=norm(np.gradient(ctrl,axis=0))
                outer=norm(np.cross(pitch,widthvec))
                if outer[6]@np.array([mid[0],0,mid[2]])<0:
                    outer=-outer
                height=rng.uniform(.00044,.00139)
                if sec in (0,1):
                    height*=1.63
                a=np.linspace(0,1,14)
                wave=np.sin(a*np.pi)
                ctrl+=scalar(wave**.6*height-.00012)*outer
                ctrl+=scalar(wave*rng.uniform(-.0017,.0017)+a**4*rng.uniform(-.0027,.0027))*widthvec
                ctrl+=scalar(a**4*rng.uniform(-.005,.004))*pitch
                wid=rng.uniform(.000065,.000208)*(.12+.88*(np.sin(np.pi*a)**.5))*(1-.13*a)
                pos=np.stack((ctrl-scalar(wid)*widthvec,ctrl+scalar(wid)*widthvec),axis=1).reshape(-1,3)
                normal=np.repeat(outer,2,axis=0)
                uv=np.column_stack((np.tile([.987,.998],14),np.repeat(a*.96+.02,2)))
                for ii in range(13):
                    q=base+ii*2
                    tris.append(np.array([[q,q+2,q+1],[q+1,q+2,q+3]]))
                points.append(pos)
                uvs.append(uv)
                ns.append(normal)
                base+=28
        rigid(9,0,np.vstack(points),np.vstack(tris),np.vstack(ns),np.vstack(uvs))
        print('Tapered strokes', (base-len(v))//28)
        # Follow the UV flow of each lock. Fine bands and pigment variation prevent flat clumps.
        tex=patch(14,'f')
        Y,X=np.mgrid[:1024,:1024].astype('f')/1024
        phase=2*np.pi*(X+.0014*np.sin(Y*7+X*17)+.00055*np.cos(14*Y+X*7))
        hairgrain=blur(rng.standard_normal(X.shape).astype('f'),(22,.92),mode='wrap')*14
        coarse=blur(rng.standard_normal(X.shape).astype('f'),(72,4.6),mode='wrap')*58
        curve=.31+.69*e(Y-.48,.31)
        l=.62*tex[:,:,0]+1.4+curve*(5.0*coarse+7*hairgrain+5*np.cos(89*phase)+3*np.sin(167*phase)+4*np.sin(37*phase))
        h=np.maximum(0,np.sin(81*phase+np.sin(27*phase)))**13
        l+=h*24*curve
        l+=6*e(Y-.44+.05*np.cos(19*phase),.14)
        l=np.clip(l,5,68)
        l[:,1010:1024]=np.clip(32+10*hairgrain[:,1010:1024]+21*e(Y[:,1010:1024]-.43,.16),20,82)
        pic(14,scalar(l)*[1,.875,.845],'Sable')
        spec(18,.132)
        mats[18]['pbrMetallicRoughness']['roughnessFactor']=.51
        mats[18]['name']='KGR_R32_Fringe'
    hair()

    def hood():
        for j in (0,1,3):
            v,t,u=attrs(11,j)
            w=v.copy()
            x,y=screen(v).T
            A=abs(x-395)
            z=v[:,2]*1000
            front=sm(-17,68,z)
            # Shape all three layers together to preserve their seams.
            w[:,0]+=np.sign(x-395)*front*(-.0043*e(y-253,78)*e(A-170,70)+.0041*e(y-555,100)*sm(180,247,A))
            w[:,1]+=front*(-.0034*e(y-145,56)*e(A,111)+.002*e(y-191,84)*e(A-126,41))
            w[:,2]+=front*(-.0044*e(y-315,74)*e(A-209,74)+.0038*e(y-489,97)*e(A-250,80))
            w[:,2]+=.011*e(z+171,59)*e(y-330,164)
            brush(11,j,w)
        # Turned brass pins with rolled rims, convex faces and a faceted eight-point rosette.
        V=[]
        F=[]
        UV=[]
        N=[]
        for sign in [-1,1]:
            center=np.array([sign*(.1050 if sign<0 else .1093),1.676,.014])
            axis=norm(np.array([sign*.934,.243,.242]))
            ex=norm(np.cross([0,1,0],axis))
            ey=norm(np.cross(axis,ex))

            def add(pt,no,val):
                V.append(center+np.array(pt)@np.stack((ex,ey,axis))*.001)
                N.append(norm(np.array(no)@np.stack((ex,ey,axis))))
                UV.append((val,.5+.34*np.sin(pt[0]*1.8+pt[1]*2.8)))
                return len(V)-1
            rows=[(.14,3.32,.0,1,.55),(4,3.2,.063,1,.56),(10.4,2.25,.25,1,.52),(13,1.46,.27,1,.45),(13.6,1.29,.0,1,.18),(14,1.58,-.83,.64,.32),(14.45,2.38,-.5,.8,.72),(15.1,2.53,.1,1,.83),(15.84,2.01,.74,.64,.7),(16.1,1.16,1,0,.42),(16.1,-3.5,1,0,.24),(15,-6.4,.4,-.7,.15),(.14,-6.4,0,-1,.15)]
            count=48
            init=len(V)
            for r,d,rn,dn,val in rows:
                for i in range(count):
                    a=i*2*np.pi/count
                    c,s=np.cos(a),np.sin(a)
                    add([r*c,r*s,d],[rn*c,rn*s,dn],val)
            for j in range(len(rows)-1):
                for i in range(count):
                    a=init+j*count+i
                    b=init+j*count+(i+1)%count
                    F.extend([[a,a+count,b],[a+count,b+count,b]])
            for j in [0,len(rows)-1]:
                cn=add([0,0,rows[j][1]],[0,0,1 if j==0 else -1],.54)
                for i in range(count):
                    a=init+j*count+i
                    b=init+j*count+(i+1)%count
                    F.append([cn,a,b] if j==0 else [cn,b,a])
            for j in range(8):
                a=np.pi*j/4+.025
                c,s=np.cos(a),np.sin(a)
                r=11.2 if j%2==0 else 7.8
                z=2.27 if j%2==0 else 2.92
                for side in [-1,1]:
                    origin=add([0,0,4.85],[0,0,1],.84)
                    v1=add([c*r,s*r,z],[.1*c,.1*s,1],.57)
                    v2=add([c*2.4-s*side*1.46,s*2.4+c*side*1.46,3.15],[-side*.7*s,side*.7*c,.75],.7 if side==1 else .35)
                    F.append([origin,v1,v2] if side>0 else [origin,v2,v1])
        rigid(11,2,np.array(V),np.array(F),np.array(N),np.array(UV))
        y,x=np.mgrid[:256,:256].astype('f')/256
        pat=rng.normal(size=x.shape)*4+blur(rng.normal(size=x.shape),3)*51
        pic(36,np.array([47,27,21])+scalar(x)*[156,120,79]+scalar(pat)*[1,.87,.84],'Antique_Brass')
        mats[43]['pbrMetallicRoughness'].update(metallicFactor=.75,roughnessFactor=.665,baseColorFactor=[.35,.42,.51,1])
        spec(43,.31)
        mats[43]['name']='KGR_R32_Hood_Rosettes'
    hood()

    def fabric():
        # Preserve the sewn edge and seam masks. Height and colour share thread directions.
        for i,ni,name,h,w in [(15,35,'Hood',2048,2048),(8,37,'Cowl',1536,512),(23,38,'Mantle',1536,384),(16,39,'Lap',1024,480),(6,5,'Cape',1440,1880)]:
            d=np.array(img(i).convert('RGB').resize((h,w),Image.Resampling.LANCZOS),dtype='f')
            orig=np.array(img(ni).convert('RGB').resize((h,w),Image.Resampling.BICUBIC),dtype='f')
            y,x=np.mgrid[:w,:h].astype('f')
            period=5.25 if i==15 else (3.7 if i==6 else 4.2)
            warp=(x*.935+y*.354+.47*np.sin(x*.08)+.37*np.cos(y*.14))*2*np.pi/period
            weft=(y*.935-x*.354+.4*np.sin(y*.063)+.61*np.cos(x*.1))*2*np.pi/period
            pick=np.cos((warp+weft)/3)
            bump=np.sin(warp)*(.5+.37*pick)+np.sin(weft)*(.5-.37*pick)+.4*pick
            grain=rng.normal(size=y.shape).astype('f')
            noise=blur(grain,1.55)*4.85
            tone=blur(d,(4.5,4.5,0))
            gold=sm(51,102,d[:,:,1])*sm(1.85,1.57,d[:,:,0]/(d[:,:,1]+1))
            if i==15:
                # Reduce large mottling while retaining the embroidered thread.
                q=d[:,:,0]
                keep=np.maximum(gold,sm(124,178,q))*.87
                d+=scalar(1-keep)*(.38*(tone-d))
                d*=np.array([.806,.962,1.09])
                d+=np.array([3.,.5,1.3])
                d+=scalar(keep)*[13,7,4]
            if i==8:
                d*=np.array([1.23,1.08,1.12])
            if i in (23,16):
                d*=np.array([1.01,.98,.99])
            if i==6:
                d*=np.array([.96,.99,1.025])
            d+=scalar(6.85*bump+3.75*grain+3.65*noise)*[1,.65,.58]
            dy,dx=np.gradient(bump+.29*grain+.24*noise)
            grad=np.stack((-dx,-dy),2)
            amp=22 if i==15 else 15
            orig[:,:,:2]=127.5+(orig[:,:,:2]-127.5)*(.49 if i in [15,8] else .66)+amp*grad
            orig[:,:,2]=127.5+np.sqrt((127.5**2-np.square(orig[:,:,:2]-127.5).sum(2)).clip(0))
            pic(i,d,name+'_Wine_Twill')
            pic(ni,orig,name+'_Weave')
        for i in (9,10,19,22,29):
            spec(i,.135)
            mats[i]['normalTexture']['scale']=.76 if i in [19,10] else .6
        # Lower the front of the hood and redistribute the cowl towards the shoulder.
        for j in range(6):
            v,t,u=attrs(6,j)
            x,y=screen(v).T
            z=v[:,2]*1000
            w=v.copy()
            a=abs(x-395)
            if j>=2:
                k=sm(79,120,z)*sm(929,876,y)
                w[:,0]*=1-.097*k
                w[:,1]+=.0068*k
                w[:,2]-=.002*k
            if j==1:
                k=sm(10,37,z)*sm(804,700,y)
                w[:,1]+=.0058*k*e(a,86)
                w[:,0]*=1+.04*k
            if j==0:
                k=sm(10,82,z)*sm(618,682,y)
                w[:,0]*=1+.081*k*e(y-727,76)
                w[:,1]+=.0038*k*e(y-838,95)
            brush(6,j,w)
        pigment(13,[.44,.48,.5])
        pigment(11,[.81,.81,.81])
        pigment(12,[.9,.78,.73])
        pigment(18,[.92,.92,.96])
        # The standing cape has a deep arch behind the shoulder. Ease it into the waist, spread the skirt.
        v,t,u=attrs(5)
        x,y,z=v.T
        w=v.copy()
        wing=sm(.092,.246,abs(x))
        w[:,0]*=1+sm(1.16,.49,y)*.141
        w[:,2]+=.032*e(y-1.168,.112)+.024*sm(.96,.54,y)+wing*.047*sm(1.12,.61,y)
        w[:,1]+=.018*sm(.67,.42,y)*wing
        brush(5,0,w,.68,0)
    fabric()
    write(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original R31 GLB")
    parser.add_argument("output", type=Path, help="New GLB path")
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Choose a separate output file")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    build(args.source, args.output)
    print("R32 SHA-256", hashlib.sha256(args.output.read_bytes()).hexdigest())
