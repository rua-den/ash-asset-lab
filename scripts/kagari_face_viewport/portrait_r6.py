"""R6 target: a non-metallic, readable gaze and layered nape.
Apply inside the live R5 Blender MCP scene only.
"""
from collections import defaultdict
from math import cos, exp, sin, pi
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ns=bpy.app.driver_namespace
DIR=Path(bpy.data.filepath).parent

def smooth(a,b,v):
    t=max(0.,min(1.,(v-a)/(b-a)))
    return t*t*(3.-2.*t)

def exp2(x): return exp(-x*x)

def capture(obj):
    key='r6-origin-'+obj.name
    if key not in ns:ns[key]=tuple(v.co.copy() for v in obj.data.vertices)
    return ns[key]

def components(mesh):
    adj=defaultdict(set)
    for ed in mesh.edges:
        i,j=ed.vertices
        adj[i].add(j); adj[j].add(i)
    seen=set()
    for v in mesh.vertices:
        i=v.index
        if i in seen: continue
        q=[i]; points=[i]; seen.add(i)
        while q:
            for j in sorted(adj[q.pop()]-seen):
                points.append(j); q.append(j); seen.add(j)
        yield points

def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

def gaze():
    ob=bpy.data.objects['Eyebrows']; src=capture(ob); me=ob.data
    body=bpy.data.objects['Superhero_Female']
    face=capture(body)
    base=next(o for o in bpy.data.scenes['B'].objects if o.name.startswith('Superhero_Female'))
    assert len(base.data.vertices)==len(face)
    skin_seams=defaultdict(list)
    amp=float(ns.get('r6-gaze-strength',1.))
    for a,b in zip(face,body.data.vertices):
        x,y,z=tuple(v*1000 for v in a)
        r=abs(x); side=1 if x>=0 else -1
        if z<1.502*1000: continue
        # Lift the outer eye line while slightly relaxing the upper eye's
        # rounding. Leave the lower rim and medial corner attached.
        eye=smooth(-50,-66,y)*smooth(1647,1655,z)*smooth(1669,1662,z)
        outer=smooth(38,53,r)*smooth(60,50,r)
        z+=amp*eye*(.80*smooth(27,44,r) + .24*exp2((r-31)/9.5))
        x+=amp*side*.42*outer*eye
        y-=amp*.20*outer*eye
        lip=exp2((z-1590)/14)*smooth(-72,-94,y)
        z+=amp*lip*(.65*exp2((r-20)/9)-.22*exp2(r/11))
        y+=amp*.28*lip*exp2((r-14)/12)
        b.co=Vector((x,y,z))*.001
        if a.z<1.620:
            k=tuple(round(c,5) for c in base.data.vertices[b.index].co)
            skin_seams[k].append(b)
    for group in skin_seams.values():
        if len(group)<2:continue
        avg=sum([v.co for v in group],Vector())/len(group)
        if avg.z>1.502:
            for v in group: v.co=avg
    body.data.update()
    bidx=set()
    for ids in components(me):
        if len(ids)>3 and min(src[i].z for i in ids)>1.662:
            bidx.update(ids)
    assert len(bidx)>100
    rcoords=np.array([(abs(src[i].x)*1000,src[i].z*1000,src[i].y*1000) for i in sorted(bidx)])
    for i,(a,b) in enumerate(zip(src,me.vertices)):
        x,y,z=tuple(v*1000 for v in a)
        r=abs(x); s=1 if x>=0 else -1
        if i in bidx:
            width=np.exp(-((rcoords[:,0]-r)/3.3)**2)
            zavg=float(np.dot(width,rcoords[:,1])/sum(width))
            yavg=float(np.dot(width,rcoords[:,2])/sum(width))
            t=smooth(18,56,r)
            # Plane down the plaque-like convexity, and taper the eyebrow
            # toward its temple without thickening the raised center.
            z+=amp*((.37+.27*t)*(zavg-z)+.88*exp2((r-36.5)/13)
                +.44*exp2((r-15)/10)-.30*smooth(48,60,r))
            y+=amp*(.22+.33*t)*(yavg-y)
            y+=amp*.27*exp2((r-37)/16)
        else:
            line=1652.15+7.71*exp2((r-33.)/15.0)+.65*smooth(38,51,r)
            up=smooth(1653.4,1657.3,z)*exp2((r-33)/22)
            z+=amp*(.58*up*(line-z)+.33*up + .91*smooth(36,54,r)*smooth(1651,1657,z))
            x+=amp*s*.81*smooth(37,54,r)*smooth(1650,1659,z)
            y+=amp*(.29+.6*up)
        b.co=Vector((x,y,z))*.001
    me.update()
    m=me.materials[0]; p=principled(m); nodes=m.node_tree.nodes
    p.inputs['Roughness'].default_value=.83
    p.inputs['Specular IOR Level'].default_value=.235
    nodes['Mix'].inputs[7].default_value=(.011,.006,.0048,1.)
    print('R6 eye line, brows, mouth corners',len(bidx),'brow verts;',len(me.vertices)-len(bidx),'lash verts')

def original_pixels(im):
    w,h=im.size
    key='r6-buffer-'+im.name
    if key not in ns:ns[key]=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1].copy()
    return ns[key].copy()

def write(im,buffer):
    im.pixels.foreach_set(np.clip(buffer,0,1)[::-1].ravel())
    im.update()
    im.filepath_raw=str(DIR/(im.name+'.png'))
    im.file_format='PNG'
    im.save();im.pack()

def iris_and_margin():
    p=principled(bpy.data.materials['MI_Eyes'])
    p.inputs['Roughness'].default_value=.33
    p.inputs['Specular IOR Level'].default_value=.31
    im=bpy.data.images['Kagari_DF_BrownEye']; rgba=original_pixels(im)
    yy,xx=np.mgrid[:256,:256]
    u,v=xx-126.6,yy-127.7
    r=np.hypot(u,v); th=np.arctan2(v,u)
    a=(np.clip((26-r)/7.,0,1)*np.clip((r-9)/9.,0,1))[...,None]
    # Keep sclera in shadow while giving the warm iris radial variation, not bloom.
    pattern=(.61*np.cos(th*39+r*.32)+.39*np.sin(th*58+r*.08))[...,None]*.155
    iris=np.array([.071,.044,.023])*(1.0+.46*v[...,None]/32.)
    rgba[...,:3]+=a*(iris+pattern*.16)
    white=np.clip((r-27.)/8.,0,1)[...,None]
    rgba[...,:3]*=1.-white*(.025+.054*np.exp(-((v+15)/18)**2))[...,None]
    g=np.exp(-(((u+3.6)/1.38)**2+((v+5.6)/1.45)**2))[...,None]
    rgba[...,:3]+=(np.array([.94,.89,.815])-rgba[...,:3])*g*.61
    write(im,rgba)

def nape():
    hair=bpy.data.objects['K_Hair']; src=capture(hair); me=hair.data
    t={}
    for l in me.loops:
        t[l.vertex_index]=1-me.uv_layers[0].data[l.index].uv.y
    edited=0
    for ids in components(me):
        if len(ids)!=45 or any(i not in t for i in ids):continue
        tips=[src[i]*1000 for i in ids if t[i]>.999]
        mids=[src[i]*1000 for i in ids if .49<t[i]<.51]
        if not tips or not mids:continue
        tip=sum(tips,Vector())/len(tips); mid=sum(mids,Vector())/len(mids)
        n=(min(ids)*.018407)%1.
        s=1 if tip.x>=0 else -1
        # Shorten selected under-nape tips into staggered layers. Higher,
        # narrow locks curve up and back; a few longer ones keep volume.
        lower=tip.z<1550 and mid.z<1682 and tip.y>-18 and abs(mid.x)>42
        # The finer cheek plates had overlapping tips that read as wire
        # crossings at three-quarter. Seat them deeper into the bob.
        cross=tip.y<-44 and tip.z<1647 and abs(tip.x)>50 and abs(mid.x)>54
        temple=tip.y<-64 and 1647<tip.z<1670 and abs(tip.x)>48
        tuck=min(ids) in (2439,2484,4059,4104,4554,4599,4644,4824,4869,4914)
        if not (lower or cross or temple or tuck):continue
        edited+=1
        for i in ids:
            u=t[i];x,y,z=tuple(v*1000 for v in src[i])
            bend=smooth(.21,1.,u)
            mid_bend=sin(pi*u)**2
            if lower:
                end=5+23*n*n
                z+=bend*end+mid_bend*(4.0-6*n)
                y+=bend*(5.+16*n)-mid_bend*4.2*(1-n)
                x+=s*(-bend*(3.0-8*n)+mid_bend*(3.9*n-1.6))
            elif cross:
                y+=(8+10*n)*bend
                x+=s*((1.4+2.4*n)*mid_bend-(2.8+3.3*n)*bend)
                z+=bend*(6.8+2.*cos(min(ids)))-mid_bend*(2.5-2*n)
            elif temple:
                y+=(5.2+3.6*n)*bend
                x+=s*((2.1+3.2*n)*bend - .9*mid_bend)
                z+=bend*(1.9+2.0*n)
            if tuck:
                x-=s*(2.8+5.2*n)*bend
                y+=(3.9+3.8*n)*bend
                z+=bend*(1.3+5.2*n)
            me.vertices[i].co=Vector((x,y,z))*.001
    me.update()
    print('R6 temple and nape retouch without new geometry:',edited,'existing layers')

gaze()
iris_and_margin()
nape()
bpy.context.view_layer.update()
