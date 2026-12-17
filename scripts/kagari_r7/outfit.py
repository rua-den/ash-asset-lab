"""Kagari R7 outfit. Execute once via live Blender MCP on a fresh exact R6 glTF import.
No external files, keyframes, object transforms, rig or face edits. All geometry in local metres.
"""
import bpy
from math import cos,sin,pi,exp,tau
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
import numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
O=bpy.data.objects
arm=O['Armature']
assert len(arm.data.bones)==65 and len(arm.animation_data.nla_tracks)==53
def get(n): return O['K_'+n]
body=get('Outfit.001')
boots=get('Boots')
cape=get('Cape_R2_Seamed')
assert len(body.data.vertices)==1564 and len(cape.data.vertices)==1548
assert len(body.data.shape_keys.key_blocks)==3 and len(cape.data.shape_keys.key_blocks)==10
assert len(get('Pouch').data.vertices)==247
assert not bpy.data.materials.get('KGR_R7_Saddle')
edited={}
def remember(o):edited[o.name]=[len(o.data.vertices),sum(len(p.vertices)-2 for p in o.data.polygons)]
def lin(c):
 return tuple(((v/255+.055)/1.055)**2.4 for v in c)+(1.,)
def surface(name,col,rough=.69,metal=0.,grain=None):
 # Blender-generated, packed tile, sRGB. Fixed seed and tileable nested wavelengths.
 ident='KGR_R7_'+name
 m=bpy.data.materials.new(ident); m.use_nodes=True
 m.use_backface_culling=False
 m.diffuse_color=lin(col);m.roughness=rough;m.metallic=metal
 nodes=m.node_tree.nodes; bs=next(t for t in nodes if t.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=lin(col)
 bs.inputs['Metallic'].default_value=metal
 bs.inputs['Roughness'].default_value=rough
 bs.inputs['Specular IOR Level'].default_value=.34
 if grain:
  n=256
  a,b=np.mgrid[0:n,0:n].astype('f')*tau/n
  rng=np.random.default_rng(417)
  rnd=rng.standard_normal((n,n)).astype('f')
  w=np.sin(3*a+2*b+np.cos(9*a-b))*np.cos(4*b-3*a)
  u=np.sin(19*a+16*b+2*np.sin(11*a+6*b))*.5+.5*np.sin(35*a-43*b)
  if grain=='hide':
   crack=np.maximum(0,1-np.abs(np.sin(7*a-8*b+1.22*w+.58*u+1.08*np.sin(4*a+3*b)))*6)**1.5
   crack*=np.maximum(0,.55+w+.26*rnd)
   grainval=.122*rnd+.139*w+.076*u+.63*crack
  elif grain=='wool':
   knot=np.sin(56*a+31*b+.85*w)*np.sin(21*a-58*b)
   twill=np.sin(16*a+1.68*np.arcsin(np.sin(9*b))+.36*u)
   grainval=.139*rnd+.18*knot+.115*w+.119*u+.11*twill
  elif grain=='flax':
   grainval=.047*rnd+.077*np.sin(89*a+.75*u)+.041*np.sin(72*b+1.4*w)+.062*w
  q=np.empty((n,n,4),dtype='f'); q[:,:,3]=1
  q[:,:,:3]=np.clip((1+grainval[:,:,None])*np.asarray(col)[None,None,:]/255,0,1)
  im=bpy.data.images.new(ident+'_Tile',n,n,alpha=False,float_buffer=False)
  im.colorspace_settings.name='sRGB';im.pixels.foreach_set(q.ravel());im.update();im.pack()
  tex=nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-440,300)
  m.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
  nodes.active=tex
 return m
saddle=surface('Saddle',(57,40,34),.61,grain='hide')
walnut=surface('Walnut',(46,33,31),.62,grain='hide')
umber=surface('Burnish',(102,69,51),.62,grain='hide')
bronze=surface('OldBrass',(191,146,94),.43,.68)
ridge=surface('BrassHighlight',(202,159,105),.41,.65)
sole=surface('BlindSole',(33,25,25),.78)
wool=surface('InkWool',(39,34,36),.8,grain='wool')
crease=surface('FoldValley',(27,22,24),.82,grain='wool')
purl=surface('FoldLip',(50,43,43),.77,grain='wool')
russet=surface('Thread',(114,58,47),.8)
flax=surface('Flax',(200,177,151),.84,grain='flax')
fold=surface('FlaxShadow',(159,134,114),.89,grain='flax')
hem=surface('Cord',(89,58,47),.71)
ox=surface('DarkSeam',(51,33,32),.76)
Z=V((0,0,1)); X=V((1,0,0)); Y=V((0,1,0))
def S(a,b,u):
 t=max(0,min(1,(u-a)/(b-a)));return t*t*(3-2*t)
def polar(az):return V((sin(az),-cos(az),0))
def nearest_weights(o,ids,fac):
 allw={}
 for i,c in zip(ids,fac):
  for g in o.data.vertices[i].groups:
   if c*g.weight>0:
    k=o.vertex_groups[g.group].name
    allw[k]=allw.get(k,0)+g.weight*c
 vals=sorted(allw.items(),key=lambda e:(-e[1],e[0]))[:4]
 total=sum(q for _,q in vals)
 return {k:q/total for k,q in vals}
class Shell:
 # Nearest barycentric weights, not automatic bone parenting.
 def __init__(self,o,flt=None):
  self.o=o
  self.pos=[v.co.copy() for v in o.data.vertices]
  self.faces=[tuple(p.vertices) for p in o.data.polygons if flt is None or flt(p)]
  self.bvh=BVHTree.FromPolygons(self.pos,self.faces,all_triangles=True)
 def skin(self,p):
  q,_,i,_=self.bvh.find_nearest(p); ids=self.faces[i];vs=[self.pos[j]for j in ids]
  return nearest_weights(self.o,ids,poly_3d_calc(vs,q))
 def outward(self,origin,d,r,h):
  p,n,i,_=self.bvh.ray_cast(origin,d,r)
  if p is None:p=self.bvh.find_nearest(origin+d*r)[0]
  return p+d*h
 def front(self,x,z,h):
  p=V((x,-.25,z));hit=self.bvh.ray_cast(p,Y,.4)[0]
  if hit is None:hit=self.bvh.find_nearest(V((x,-.045,z)))[0]
  return hit-Y*h
def texture_uv(o,scale=.19):
 me=o.data
 uv=(me.uv_layers[0] if me.uv_layers else me.uv_layers.new()).data
 for f in me.polygons:
  n=f.normal
  i,j= (1,2) if abs(n.x)>max(abs(n.y),abs(n.z)) else ((0,1) if abs(n.z)>abs(n.y) else (0,2))
  for li in f.loop_indices:
   v=me.vertices[me.loops[li].vertex_index].co
   uv[li].uv=(v[i]/scale,v[j]/scale)
class Draft:
 def __init__(self,n,skin):
  self.o=get(n);remember(self.o);self.skin=skin;self.v=[];self.f=[];self.m=[];self.l=[];self.w=[];self.s=[]
 def vert(self,p,w=None):
  p=V(p);self.v.append(p);self.w.append(w if w else self.skin(p));return len(self.v)-1
 def face(self,f,m,smooth=True):
  if m not in self.l:self.l.append(m)
  self.m.append(self.l.index(m));self.f.append(tuple(f));self.s.append(smooth)
 def strip(self,rows,m,closed=False,flip=False,smooth=True,weight=None):
  rows=[[self.vert(p,weight) for p in r]for r in rows]
  for i,(a,b)in enumerate(zip(rows,rows[1:])):
   for j in range(len(a) if closed else len(a)-1):
    k=(j+1)%len(a);ids=(a[j],a[k],b[k],b[j])
    self.face(ids[::-1] if flip else ids,m[i]if type(m)==list else m,smooth)
  return rows
 def tube(self,path,m,r,sides=4,loop=False,weight=None):
  rows=[]; last=None
  for i,p in enumerate(path):
   t=path[(i+1)%len(path) if loop else min(i+1,len(path)-1)]-path[(i-1) if loop else max(0,i-1)]
   if last is None:last=X if abs(t.normalized().x)<.8 else Y
   b=t.cross(last).normalized();a=b.cross(t).normalized();last=a
   rows.append([p+(a*cos(j*tau/sides)+b*sin(j*tau/sides))*r for j in range(sides)])
  if loop:rows.append(rows[0])
  self.strip(rows,m,True,weight=weight)
 def stud(self,c,n,r,m,w=None):
  n=n.normalized();a=n.cross(Z if abs(n.z)<.88 else X).normalized();b=n.cross(a)
  edge=[self.vert(c+(a*cos(i*tau/7)+b*sin(i*tau/7))*r,w) for i in range(7)]
  v=self.vert(c+n*(r*.48),w)
  for i in range(7):self.face((edge[i-1],edge[i],v),m)
 def buckle(self,c,t,width,height,gauge,w=None):
  t=t.normalized();n=t.cross(Z)
  x=width*.5;z=height*.5;d=gauge*1.35
  points=[(-x+d,-z),(x-d,-z),(x,-z+d),(x,z-d),(x-d,z),(-x+d,z),(-x,z-d),(-x,-z+d)]
  self.tube([c+t*a+Z*b for a,b in points],bronze,gauge,5,True,w)
  self.tube([c-t*(x+gauge*.3)+n*gauge,c+t*x*.34+n*gauge*.45],ridge,gauge*.56,5,False,w)
 def finish(self):
  o=self.o;assert not o.data.shape_keys
  me=bpy.data.meshes.new('KGR_R7_'+o.name);me.from_pydata(self.v,[],self.f)
  for m in self.l:me.materials.append(m)
  for f,s,k in zip(me.polygons,self.s,self.m):f.material_index=k;f.use_smooth=s
  me.update()
  o.data=me
  for i,ws in enumerate(self.w):
   assert 1<=len(ws)<=4 and abs(sum(ws.values())-1)<.0001,(o.name,i,ws)
   for k,v in ws.items():
    assert k in arm.data.bones
    (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i],v,'REPLACE')
  texture_uv(o)
  me.update()
  assert len(me.vertices)==len(self.v)
  print(o.name, len(self.v),sum(len(f)-2 for f in self.f),'tri')
shell=Shell(body)
def tunic(a,z,h):
 return shell.outward(V((0,0,z)),polar(a),.22,h)
def leg(a,z,h,sg=-1):
 return shell.outward(V((sg*.09,.024,z)),polar(a),.135,h)

# Two fitted thigh belts. Cast from inside the right leg (not through the left leg).
def rightband(p):
 w=shell.skin(p)
 other=w.pop('thigh_l',0.)
 w['thigh_r']=w.get('thigh_r',0.)+other
 return w
rig=Draft('LeatherRig',rightband)
hardware=Draft('Hardware',rightband)
def hoop(dst,getpoint,z,width,materials,segments=32,skew=.0):
 r=[]
 for t,h in [(-1,-.002),(-.95,.0003),(-.75,.0015),(0,.0018),(.75,.0015),(.95,.0003),(1,-.002)]:
  ring=[]
  for i in range(segments):
   a=tau*i/segments; v=z(a) if callable(z) else z
   ring.append(getpoint(a,v+.5*t*width+skew*sin(a),h))
  r.append(ring)
 dst.strip(r,materials,True)
def nearleg(a,z,h):return leg(a,z,.008+h)
for z,w,sk in [(.805,.030,.008),(.706,.028,.006)]:
 hoop(rig,nearleg,z,w,[walnut,umber,saddle,saddle,umber,walnut],32,sk)
 a=-.40;c=nearleg(a,z+sk*sin(a),.005)
 tang=nearleg(a+.06,c.z,.005)-nearleg(a-.06,c.z,.005)
 hardware.buckle(c,tang,.032,.029,.0029,rightband(c))
 for da in [-.52,-.35]:
  rig.strip([[nearleg(a+da+u,z+v+sk*sin(a+da),.0045)for u in (-.045,.045)]for v in (-w*.6,0,w*.6)],walnut)
 for da in [-.52,.41,.56,.71]:
  d=a+da; p=nearleg(d,z+sk*sin(d),.0023)
  hardware.stud(p,polar(d),.0028,bronze if da<0 else sole)
rig.finish();hardware.finish()
# Low V waist, continuous front buckle and asymmetric harness to the left pouch.
belt=Draft('Belt',shell.skin)
def waist(a):return 1.078+.029*(1-cos(a))*.5+.019*abs(sin(a))
def waistpt(a,z,h):return tunic(a,z,.011+h)
hoop(belt,waistpt,waist,.042,[walnut,umber,saddle,saddle,umber,walnut],52)
def beltface(x,z,h):return shell.front(x,z,.014+h)
c=beltface(0,1.080,.006)
belt.buckle(c,X,.048,.043,.0044,shell.skin(c))
for d in (-1.33,-.72,.62,1.16,2.3,-2.3):
 belt.strip([[waistpt(d+u,waist(d)+v,.0045)for u in (-.048,.048)]for v in (-.024,-.018,0,.018,.024)],walnut)
 belt.stud(waistpt(d,waist(d),.005),polar(d),.0038,bronze)
for d in (-.31,-.45,-.58,.34,.47):
 belt.stud(waistpt(d,waist(d),.0025),polar(d),.003,sole)
# A downward-running baldric ends inside the bag's short suspension loops.
for sg in (-1,1):
 rows=[]
 for i in range(16):
  u=i/15
  if sg==1:
   a=.14+1.16*u; z=1.078-.051*u
   rows.append([tunic(a,z+.016*t,.013+(.003 if abs(t)<1 else .001))for t in (-1,-.82,.82,1)])
  else:
   z=1.095-.276*u;x=-.092-.049*S(1.10,.84,z)
   rows.append([shell.front(x+t*.010,z,.013+(.002 if abs(t)<1 else .000))for t in (-1,-.82,.82,1)])
 belt.strip(rows,walnut,flip=True)
 for i in (3,6,9,12):
  p=rows[i][1].lerp(rows[i][2],.5)
  n=V((p.x,p.y,0)).normalized()
  belt.stud(p+n*.001,n,.0032,bronze if i in (3,12) else sole)
belt.finish()
# Left hip (positive X in rest basis); one rigid flap, padded body and doubled loops.
# Keep body attachment on pelvis/thigh_l, not the right thigh's original group.
def bagweight(p):
 return {'pelvis':1.}
bag=Draft('Pouch',bagweight)
N=polar(1.03);T=Z.cross(N)
def boxpt(x,y,z):
 return V((.191,-.063,z+.018))+N*y+T*x+V((.012,-.003,0))*S(1.028,.906,z)
outline=[(-.044,-.010),(-.037,-.022),(.037,-.022),(.044,-.010),(.044,.011),(.035,.023),(-.035,.023),(-.044,.011)]
rings=[[boxpt(x*f,y*f,z)for x,y in outline]for f,z in ((.81,.900),(.98,.907),(1,.938),(1,.996),(.9,1.015))]
rr=bag.strip(rings,[walnut,saddle,saddle,walnut],True,True)
bag.face(rr[0],walnut);bag.face(rr[-1][::-1],walnut)
flap=[[boxpt(.043*u,y,z+.013*abs(u)**2*k)for u in (-1,-.84,-.5,0,.5,.84,1)]for z,y,k in [(1.006,-.017,0),(1.021,-.007,0),(1.019,.021,0),(1.009,.028,0),(.983,.030,.45),(.961,.030,1)]]
bag.strip(flap,walnut,flip=True)
bag.tube(flap[-1],umber,.0019,4)
for u in (-1,1):
 bag.tube([boxpt(.037*u,.023,z)for z in (.912,.94,.98)],hem,.0015,4)
 for z in (.915,.984):bag.stud(boxpt(.037*u,.030 if z>.98 else .023,z),N,.003,bronze)
 end=waistpt(1.14+u*.17,waist(1.14+u*.17),.004)
 # Two oblong keepers, real thickness visible in profile.
 start=boxpt(.023*u,-.005,1.013)
 rings=[[ctr+T*tx+N*ny for tx,ny in ((-.009,-.003),(.009,-.003),(.009,.003),(-.009,.003))]for ctr in (start,start.lerp(end,.6)+N*.003,end)]
 bag.strip(rings,saddle,True,True,False)
 bag.stud(start.lerp(end,.60)+N*.006,N,.0033,bronze)
bag.stud(boxpt(0,.031,.976),N,.0062,bronze)
# Shape a shallow satchel rather than a block. Top loops stay belted; the lower
# edge rolls toward the front and follows the thigh instead of folding through it.
def seat_bag():
 x,y,h,a,depth,high,low,width,height,u,v,kx,ky=(-34.53,-31.76,15.23,0.1,0.71,0.22,0.61,0.98,0.96,10.16,-17.93,-1.77,1.15)
 for i,p in enumerate(bag.v):
  fac=max(0.,min(1.,(1.099-p.z)/.059))
  r=max(0.,min(1.,(1.032-p.z)/.114))
  dx=p.x-.191;dy=p.y+.063
  local_x=(dx*cos(1.03)+dy*sin(1.03))*width
  local_y=(-dx*sin(1.03)+dy*cos(1.03))*depth
  ang=1.03+a
  p.x+=(local_x*cos(ang)-local_y*sin(ang)-dx+.001*x)*fac+.001*u*r
  p.y+=(local_x*sin(ang)+local_y*cos(ang)-dy+.001*y)*fac+.001*v*r
  k=fac*(high+(low-high)*max(0.,min(1.,(1.036-p.z)/.110))+dx*kx+dy*ky)
  k=max(0.,min(k,.99))
  bag.w[i]={'pelvis':1-k,**({'thigh_l':k}if k>.00001 else {})}
  p.z+=((p.z-.98)*(height-1)+.001*h)*fac
seat_bag()
bag.finish()
# Tailored torso. Lay thread against the actual fitted jumpsuit so it does not
# float several centimetres ahead of the rib cage in the side view.
tail=Draft('Tailoring',shell.skin);line=Draft('Filigree',shell.skin)
def trace(dst,path,h,w,m):
 rows=[]
 for i,(x,z)in enumerate(path):
  a=path[max(0,i-1)];b=path[min(i+1,len(path)-1)]
  v=V((b[1]-a[1],a[0]-b[0])).normalized()
  rows.append([shell.front(x+v.x*t*w,z+v.y*t*w,h+(.0009 if t==0 else 0))for t in (-1,0,1)])
 dst.strip(rows,m,flip=False)
for sg in (-1,1):
 path=[]
 for i in range(24):
  u=i/23;z=1.069+.326*u;x=sg*(.069+.022*(u-.40)**2+.016*exp(-((u-.80)/.18)**2))
  path.append((x,z))
 trace(tail,path,.003,.0041,ox)
 trace(tail,path,.0042,.0014,russet)
 trace(tail,[(x+sg*.004,z)for x,z in path],.0035,.0008,hem)
 path=[(sg*u*.089,1.303+.057*u-.008*u*(1-u))for u in (i/16 for i in range(17))]
 trace(line,path,.004,.0044,ox);trace(line,path,.0052,.0016,russet)
trace(tail,[(0,1.07+i*.012)for i in range(27)],.003,.010,walnut)
for x in (-.007,.007):
 trace(tail,[(x,1.071+i*.012)for i in range(27)],.004,.00115,hem)
trace(line,[(u*.069,1.303-.085*u)for u in (i/16 for i in range(17))],.0035,.00155,russet)
for i in range(5):
 p=shell.front(0,1.244+i*.023,.006);line.stud(p,-Y,.0026,bronze)
tail.finish();line.finish()
# Replace partly buried floating skirt fragments with fitted front and side
# inseams and low-profile kneecap darts in the continuous charcoal trouser.
panel=Draft('TunicPanels',shell.skin);trouser=Draft('TrouserDetail',shell.skin)
for sg in (-1,1):
 path=[(sg*(.072+.038*u),1.086-.60*u)for u in (i/36 for i in range(37))]
 trace(panel,path,.0026,.0037,ox)
 trace(panel,path,.0036,.0014,hem)
 # Six shallow radial folds each side have tapered volume and occluded
 # undersides. Gather at the boot and follow the outer knee flex crease.
 for i,(z,arc,span,slant,depth) in enumerate((
   (.506,.13,1.37,.016,.007),(.529,-.09,1.08,-.017,.006),
   (.552,.17,1.32,.012,.005),(.581,.46,.95,-.021,.005),
   (.608,.02,.98,.018,.004),(.633,.16,1.16,.004,.004))):
  rr=[]
  for dz,extra in ((-.009,.0006),(-.004,.0027),(0.,depth),(.004,.0038),(.012,.0005)):
   row=[]
   for j in range(14):
    t=j/13;u=t*2-1
    a=(arc+u*span)*sg
    taper=.07+.93*sin(t*pi)**.71
    v=z+dz*taper+slant*u+.004*cos(t*6+i+sg*.7)
    row.append(leg(a,v,.0003+taper*extra,sg))
   rr.append(row)
  trouser.strip(rr,[crease,wool,purl,wool],flip=sg<0)
 # Into the waistband, a diagonal pocket stitch and two small tension lines.
 trace(panel,[(sg*(.094+.043*u),1.060-.066*u)for u in (i/9 for i in range(10))],.0039,.0022,hem)
 for z in (.888,.918):
  path=[(sg*(.019+.071*t),z+.015*t+.007*sin(t*3.6))for t in (i/10 for i in range(11))]
  trace(panel,path,.0028,.0034,purl)
 # Broken secondary thread, two runs, to keep the seams from reading as painted lines.
 for i in range(19):
  t=.066+i*.035
  a=sg*(.077+.036*t)
  trace(panel,[(a,1.086-.60*t),(a,1.086-.60*t-.008)],.0038,.0009,umber)
 rows=[[leg(sg*(1.26+a),.487+i*.016,.003,sg)for a in (-.033,.033)]for i in range(25)]
 trouser.strip(rows,ox,flip=sg<0)
trace(panel,[(.005,.932+i*.010)for i in range(17)],.0028,.0027,ox)
panel.finish();trouser.finish()

# Material and lightweight topology refit while keeping the actor's wrist/foot weights.
def rebind(o,slots,tiling):
 remember(o)
 assert len(o.data.materials)==len(slots)
 for i,m in enumerate(slots):o.data.materials[i]=m
 texture_uv(o,tiling)
 o.data.update()
gloves=get('Gloves')
rebind(gloves,(walnut,bronze,saddle),.095)
for v in gloves.data.vertices:
 p=v.co
 h=.0027*S(.607,.644,abs(p.x))+.0036*exp(-((abs(p.x)-.64)/.022)**2)
 d=V((0,p.y-.049,p.z-1.416)).normalized()
 v.co+=d*h
gloves.data.update()
rebind(boots,(walnut,sole,saddle),.176)
for v in boots.data.vertices:
 p=v.co
 x,y,z=p; sg=1 if x>0 else -1
 if z>.115:
  d=V((x-.111*sg,y-.078,0)).normalized()
  # Soft flexion at the vamp; lift cuff slightly clear of the folded trouser.
  crush=.0033*exp(-((z-.160)/.044)**2)*sin(179*z+11*x-6*y)
  v.co+=d*(crush+.004*S(.292,.435,z))
boots.data.update()
shaft=Shell(boots,lambda f:f.material_index in (0,2))
welt=Draft('BootWelts',shaft.skin)
for sg in (-1,1):
 def bootring(a,z,h):
  return shaft.outward(V((sg*.111,.079,z)),polar(a),.108,h+.0055)
 for z,width in ((.193,.034),(.453,.032)):
  hoop(welt,bootring,z,width,[walnut,hem,walnut,walnut,hem,walnut],22)
  a=.82*sg;c=bootring(a,z,.0055)
  t=bootring(a+.11,z,.0055)-bootring(a-.11,z,.0055)
  if z<.4:
   welt.buckle(c,t,.032,.035,.0034,shaft.skin(c))
   for da in (-.47,-.75):
    d=a+da*sg;welt.stud(bootring(d,z,.0025),polar(d),.0025,sole)
  else:
   n=polar(.13*sg)
   for dz in (-.007,.007):welt.stud(bootring(.13*sg,z+dz,.003),n,.0034,bronze)
 rows=[]
 for i in range(21):
  z=.203+i*.014
  rows.append([bootring(.11*sg+t,z,-.0014)for t in (-.028,.028)])
 welt.strip(rows,hem)
 rows=[]
 for i in range(14):
  x=sg*.120+(i/13-.5)*.078
  row=[]
  for k in [-.0016,.0016]:
   y=-.080+.016*((i/13-.5)*2)**2+k
   v=shaft.bvh.ray_cast(V((x,y,.124)),-Z,.112)[0]
   if v is None:v=V((x,y,.062))
   row.append(v+Z*.0018)
  rows.append(row)
 welt.strip(rows,hem)
welt.finish()
# Rolled sleeves, ombré linen with slight overlap and a dark cuff.
def wrap_weight(p):
 w=shell.skin(p);side='l' if p.x>0 else 'r'
 for bone in list(w):
  if bone.startswith('thumb_'):
   key='hand_'+side
   w[key]=w.get(key,0.)+w.pop(bone)
 return w
wrap=Draft('Wraps',wrap_weight)
for sg in (-1,1):
 def armpt(x,a,h):
  d=V((0,-cos(a),sin(a)))
  return shell.outward(V((sg*x,.054,1.414)),d,.078,h)
 r=[]
 for x,h in ((.321,.002),(.330,.005),(.342,.006),(.345,.003),(.355,.005),(.362,.003),(.369,.008),(.373,.006),(.379,.003),(.381,.006),(.390,.008),(.397,.007)):
  r.append([armpt(x+.003*sin(a*2+35*x),a,h)for a in (tau*i/17 for i in range(17))])
 wrap.strip(r,[wool,wool,walnut,wool,wool,ox,wool,ox,wool,wool,walnut],True,sg>0)
 r=[[armpt(x+.002*sin(a*2),a,h)for a in (tau*i/26 for i in range(26))]for x,h in ((.389,.003),(.392,.005),(.394,.0065),(.396,.007),(.398,.0065),(.400,.004),(.404,.002),(.408,.001))]
 wrap.strip(r,[wool,walnut,ox,wool,wool,ox,wool],True,sg>0)
 # A crossed bias and rolled top edge on the ivory binding.
 r=[];mat=[]
 for i in range(8):
  for f,h,m in ((.0,.005,fold),(.065,.007,flax),(.63,.0085,flax),(.97,.007,fold)):
   row=[]
   for j in range(16):
    a=tau*j/16
    u=(i+f)/8
    x=.398+.223*u+sin(pi*u)*(.013*cos(a+.25*i)-.008*sin(a+1.20*i))
    row.append(armpt(x,a,h*(1.08-.23*u)+.0013*exp(-(u/.11)**2)))
   r.append(row);mat.append(m)
 wrap.strip(r,mat[:-1],True,sg>0)
 # Glove cuff bridges the wrist rather than exposing clipped skin triangles.
 r=[[armpt(x,a,h)for a in (tau*i/16 for i in range(16))]for x,h in ((.607,.006),(.614,.009),(.620,.010),(.623,.009))]
 r.append([p+X*sg*.011 for p in r[-1]])
 wrap.strip(r,[walnut,saddle,hem,walnut],True,sg>0)
 # A leather-edged dart running down the outside of the short sleeve.
 r=[[armpt(.206+i*.009,.32+da,.003)for da in (-.058,-.024,.026,.058)]for i in range(14)]
 wrap.strip(r,ox,flip=sg>0)
 r=[[armpt(.206+i*.009,.32+da,.0035)for da in (-.020,.020)]for i in range(14)]
 wrap.strip(r,hem,flip=sg>0)
 for i,x in enumerate((.291,.317)):
  r=[[armpt(x+dx+.005*sin(a),a,h)for a in (tau*k/16 for k in range(16))]for dx,h in ((-.004,.002),(.0,.0045),(.005,.002))]
  wrap.strip(r,[wool,ox],True,sg>0)
wrap.finish()

# Hem treatment. Keep entire connected roll, rig and all nine relative animated
# displacements. Inset lower sides, maintain length, add three rounded flutes.
remember(cape)
keys=cape.data.shape_keys.key_blocks
for i,v in enumerate(cape.data.vertices):
 row,col=divmod(i,43)
 u=(col-21)/21
 d=min(30,row)/30
 off=V((-.028*u*S(.33,.95,d), (.015*sin(4*pi*u+.88*d)+.008*sin(7*pi*u-1.3*d))*S(.12,.72,d)+.006*abs(u)**4*S(.02,.20,d)*(1-S(.25,.48,d)), .0115*cos(3*pi*u-.3)*S(.62,1.,d)))
 p=keys[0].data[i].co.copy()
 for k in keys:k.data[i].co+=off
 v.co=p+off
cape.data.update()
# Custom oxblood herringbone and thorn-cross emblem in the existing cape UV space.
def cloth():
 w,h=1024,1536
 j,i=np.mgrid[0:h,0:w].astype('f')
 u=(i+.5)/w;v=(j+.5)/h
 x=(u-.2835)/.543;y=(v-.011)/.977
 x=x*.476;y=(y-.287)*1.245
 rng=np.random.default_rng(738)
 wood=.034*np.sin(77*x+1.4*np.cos(y*28))+.024*np.cos(88*y+np.sin(92*x))
 weave=.065*np.sin(2380*x+3710*y)*np.sin(2380*x-3710*y)+.069*np.cos(820*y+2.15*np.arcsin(np.sin(605*x)))
 base=np.array([102,28,39],dtype='f')[None,None,:]
 rgb=(1+wood+weave+.069*rng.standard_normal(x.shape).astype('f'))[:,:,None]*base
 # Rolled binding with interrupted, warm flax saddle stitches.
 dx=.2715-np.abs(u-.2835);dy=.988-v
 edge=np.minimum(dx,dy)
 rgb*=np.where(edge<.004,.75,np.where(edge<.006,1.24,np.where(edge<.013,.93,1.)))[:,:,None]
 stitch=((abs(dx-.009)<.00094)&((v*148)%1<.67))|((abs(dy-.010)<.00077)&((u*142)%1<.68))
 rgb[stitch]=np.array((179,114,81),dtype='f')
 # Filigree has an ogee spine, outwards thorns and pierced heart.
 box=(abs(x)<.102)&(abs(y)<.148)
 a=abs(x[box]);b=y[box]
 sdf=np.full_like(a,1.)
 def line(seq):
  for (x1,y1,r1),(x2,y2,r2) in zip(seq,seq[1:]):
   X=x2-x1;Y=y2-y1;t=np.clip(((a-x1)*X+(b-y1)*Y)/(X*X+Y*Y),0,1)
   d=np.hypot(a-x1-t*X,b-y1-t*Y)-(r1+(r2-r1)*t)
   np.minimum(sdf,d,out=sdf)
 line([(0,-.123,.0004),(0,-.084,.0035),(0,-.063,.0026),(0,-.026,.004),(0,-.004,.006),(0,.088,.0026),(0,.129,.0002)])
 line([(0,-.100,.0015),(.005,-.081,.002),(.013,-.078,.0006)])
 line([(0,-.074,.002),(.009,-.066,.002),(.015,-.070,.0016),(.017,-.062,.0006)])
 line([(0,-.054,.0024),(.011,-.059,.002),(.020,-.050,.0028),(.023,-.042,.0006)])
 line([(0,-.021,.004),(.018,-.015,.0027),(.032,-.017,.004),(.051,-.032,.0016),(.052,-.022,.0004)])
 line([(0,-.004,.005),(.043,-.004,.0036),(.058,-.004,.0054),(.084,-.004,.0003)])
 line([(.038,-.003,.002),(.046,-.014,.004),(.053,-.019,.0023),(.060,-.017,.001),(.058,-.014,.0005)])
 line([(.047,-.002,.003),(.065,.012,.002),(.067,.008,.0003)])
 line([(.001,.022,.003),(.014,.012,.0026),(.032,.012,.0036),(.040,.023,.0018),(.033,.022,.0003)])
 line([(.017,.030,.001),(.024,.035,.002),(.027,.052,.0026),(.041,.062,.0016),(.034,.060,.0003)])
 line([(.023,.049,.002),(.017,.067,.003),(.021,.086,.0018),(.016,.080,.0006)])
 line([(.005,.095,.0006),(.015,.049,.001)])
 patch=rgb[box]
 t=np.clip((.0014-sdf)/.002,0,1)
 c=np.array([161,97,59],dtype='f')[None,:]*(.97+.11*np.sin(2170*b)+.10*rng.normal(size=len(t)))[:,None]
 rgb[box]=patch*(1-t[:,None])+c*t[:,None]
 px=np.ones((h,w,4),dtype='f');px[:,:,:3]=np.clip(rgb/255,0,1)
 im=bpy.data.images.new('KGR_R7_EmbroideredTrain',w,h,alpha=False,float_buffer=False)
 im.colorspace_settings.name='sRGB';im.pixels.foreach_set(px.ravel());im.update();im.pack()
 m=cape.data.materials[0].copy();m.name='KGR_R7_WineTrain'
 tex=next(t for t in m.node_tree.nodes if t.type=='TEX_IMAGE' and t.image.colorspace_settings.name=='sRGB')
 tex.image=im;m.node_tree.nodes.active=tex
 cape.data.materials[0]=m
cloth()
remember(body)
body.data.materials[0]=wool
for n,counts in edited.items():
 o=O[n]
 assert not any(not v.groups or abs(sum(g.weight for g in v.groups)-1)>.0005 for v in o.data.vertices),n
 counts.extend([len(o.data.vertices),sum(len(f.vertices)-2 for f in o.data.polygons)])
print('KAGARI_R7_OUTFIT',edited,'delta',sum(q[3]-q[1]for q in edited.values()))
bpy.context.view_layer.update()
