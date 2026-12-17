# Stage 3. Sculpt original skinned shell and layered cloth; do not change rig, slots, appendages or clips.
import bpy,sys,numpy as np
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];root=Path(a[0]);sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
if bpy.context.scene.get('Rework milestone')!='Hair':raise ValueError('Start with Hair')
report={'stage':'Body','objects':{},'clip_edits':0}
for ob in bpy.context.scene.objects:
 if ob.type!='MESH' or not ob.name[:2].isdigit():continue
 num=int(ob.name[:2])
 if num not in [2,3,4,5,6,7,10,12,14,15]:continue
 v=base(ob);x,y,z=v.T;absx=np.abs(x);side=np.sign(x);d=np.zeros_like(v)
 if num==2:
  # Broader chest plane with less beak in side view; do not move collar or lower sliding mounts.
  rib=g(z,1.369,.087);d[:,1]+=.012*sm(-.093,-.214,y)*rib;d[:,1]-=.019*sm(.07,.199,y)*rib
  d[:,0]+=side*.0065*sm(.068,.192,absx)*rib
 if num==3:
  mid=g(z,1.165,.07);d[:,0]-=side*.013*sm(.053,.153,absx)*mid;d[:,1]+=-np.sign(y)*.008*sm(.04,.135,np.abs(y))*mid
 if num==4:
  # From upper collar ridge to nested bottom loop: lift the throat opening and settle the drape on the front breastplate.
  nose=sm(-.025,-.133,y);bend=sm(1.59,1.486,z)*nose
  d[:,2]-=.026*bend;d[:,0]+=side*.011*bend*sm(.022,.12,absx);d[:,1]-=.005*g(z,1.499,.025)*nose
  rear=sm(.055,.17,y);d[:,1]-=.017*rear;d[:,2]-=.006*rear
 if num==5:
  belt=g(z,1.042,.075);d[:,0]-=side*.009*sm(.08,.205,absx)*belt;d[:,1]-=np.sign(y)*.008*sm(.055,.180,np.abs(y))*belt
 if num==6:
  fall=sm(.897,.560,z);front=sm(.028,-.093,y);rear=sm(.02,.127,y)
  d[:,2]-=fall*(.023+.010*front+.006*rear)*(1+.2*side)
  d[:,0]-=side*fall*(.014+.006*g(absx,.084,.037));d[:,1]-=fall*(.016*front-.008*rear)+.006*fall*np.sin((z-.56)*14+side*.8)
  # Two tapered fabric hems form an asymmetric split; not a uniform extrusion.
  d[:,2]+=.014*fall*sm(.125,.208,absx)
 if num==7:
  outer=sm(.244,.489,absx)
  d[:,0]-=side*(.030*outer+.006*g(absx,.289,.050));d[:,2]-=.019*outer+.0065*sm(1.56,1.637,z)
  d[:,1]-=.025*sm(.072,.197,y)*sm(.174,.374,absx)
 if num in (10,12,14):
  if num==10: d[:,1]-=.0042*sm(.095,.151,y)*g(absx,.61,.08)
  if num==12:d[:,0]-=side*.006*sm(.165,.250,absx)*g(z,.805,.121)
  if num==14:d[:,0]+=side*.0025*sm(.092,.190,absx)*g(z,.325,.084)
 if num==15:
  # In profile original footwear nose is too short. Keep sole contact and rig unaffected.
  toe=sm(-.067,-.156,y)*sm(.100,.045,z);d[:,1]-=.020*toe;d[:,2]+=.004*toe*sm(.002,.045,z)
 apply(ob,d);report['objects'][ob.name]=modstats(d)
def lift(mat,mult,bias):
 nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');dest=bs.inputs['Base Color']
 old=dest.links[0].from_socket if dest.is_linked else None
 mix=nt.nodes.new('ShaderNodeVectorMath');mix.operation='MULTIPLY_ADD';mix.name='RW | tempered finish';mix.label='Colour discipline, same source surface'
 if old:nt.links.new(old,mix.inputs[0])
 else:mix.inputs[0].default_value=tuple(dest.default_value[:3])
 mix.inputs[1].default_value=mult;mix.inputs[2].default_value=bias;nt.links.new(mix.outputs[0],dest)
for nm,mult,bias in [('Blue steel',(1.03,1.09,1.17),(.004,.009,.017)),('Obsidian',(1.05,1.08,1.12),(.005,.007,.010)),('Iron',(1.13,1.15,1.18),(.003,.005,.007)),('Gilt',(.90,1.04,1.14),(.006,.011,.009)),('Bronze',(.91,1.05,1.09),(.003,.008,.009)),('Oxblood',(1.35,1.0,1.12),(.026,.002,.005)),('Wine',(1.36,.98,1.10),(.018,.0005,.003))]:
 lift(bpy.data.materials['Kane • '+nm],mult,bias)
finish(root,'Body',report,'Kane-R3-Body-Front.png')
