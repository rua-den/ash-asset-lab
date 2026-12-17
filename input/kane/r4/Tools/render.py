import bpy,sys
from pathlib import Path
C=bpy.context;D=bpy.data;s=C.scene
args=sys.argv[sys.argv.index('--')+1:]
out=Path(D.filepath).parent/'Preview'
def draw(cam,label,pct,count):
 s.camera=D.objects['Kane | '+cam]
 s.render.resolution_percentage=pct
 s.cycles.samples=count
 s.render.filepath=str(out/('Kane-R4-'+label+'.png'))
 bpy.ops.render.render(write_still=True)
if 'check' in args:draw('Portrait','Draft',57,12)
if 'hero' in args:draw('Portrait','Portrait',100,96)
if 'turn' in args:
 draw('Front','Front',66,40)
 draw('Side','Side',60,40)
 draw('Reverse','Reverse',60,40)
if 'full' in args:
 s.render.resolution_x=740;s.render.resolution_y=1170
 draw('Full body','Body',100,42)
if 'base' in args:
 s.render.resolution_x=1122;s.render.resolution_y=1402
 D.node_groups['Kane R4 | Art direction'].nodes['Art influence'].outputs[0].default_value=0.
 draw('Portrait','Base',60,38)
