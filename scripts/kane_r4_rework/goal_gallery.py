"""Compose owner original + genuine Cycles outputs. No image is used as render substitution."""
from pathlib import Path
import json,sys,hashlib,re
from PIL import Image,ImageOps,ImageFont,ImageDraw
root=Path(sys.argv[1]).resolve();T=root/('work/gallery-canon' if 'canon-final' in sys.argv else 'work/gallery');T.mkdir(exist_ok=True)
base=sys.argv[2] if len(sys.argv)>2 else 'canon';V=root/'render'/base
M=(19,26,34);L=(232,232,229);A=(220,176,118);sub=(170,185,192)
face=[('Head-Front','Face-Front'),('Head-Side','Face-Side'),('Portrait','Portrait')]
body=[('Body-Front','Body-Front'),('Body-Side','Body-Side'),('Body-Back','Body-Back')]
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font=lambda s,b=False:ImageFont.truetype(B if b else F,s)
def G(k):return root/'goal'/('Kane-R3-'+k+'.png')
def grid(name,title,kicker,rows,footer,w,h,cols=None):
 im=Image.new('RGB',(18+max(len(r) for r in rows)*(w+16),112+len(rows)*(h+32)+44),M);d=ImageDraw.Draw(im)
 d.text((18,9),'ASH ASSET LAB  /  KANE R4  /  BLENDER 5.0.1',fill=A,font=font(18,True));d.text((18,39),title,fill=L,font=font(28,True))
 d.text((18,80),kicker,fill=sub,font=font(15))
 for y,r in enumerate(rows):
  y0=107+y*(h+32)
  for x,(p,tag) in enumerate(r):
   x0=17+x*(w+16);q=ImageOps.contain(Image.open(p).convert('RGB'),(w,h),Image.Resampling.LANCZOS)
   im.paste(q,(x0+(w-q.width)//2,y0+(h-q.height)//2))
   d.text((x0,y0+h+4),tag,fill=sub,font=font(14))
 d.text((14,im.height-35),footer,fill=sub,font=font(15))
 im.save(T/(name+'.jpg'),quality=90,optimize=True)
def four(pairs,title,stem,kicker,footer,w,h):
 cols=[('wire','38% GOAL + REAL TRIANGLE WIRE'),('clay','NO PIGMENT • CLAY'),('clean','CLEAN MESH • MATERIALS ON')]
 grid(stem,title,kicker,[[(G(g),'OWNER GOAL  /  '+g.upper())]+[(V/p/(n+'.png'),display) for p,display in cols] for g,n in pairs],footer,w,h)
four(face,'01  /  HEAD, SAME CAMERA + SCALE','goal-four-face','Two calibrated orthographic Goal views, plus one approximate perspective fit. All plates rendered in Blender.',
     'The perspective illustration is not an exact orthographic constraint. Proof plate is disabled in both final columns.',318,320)
four(body,'02  /  BODY, SAME CAMERA + STANCE','goal-four-body','Three original body shots, same independently saved compare stance for each corresponding render.',
     'Sculpt and proportions only. The standing pose remains optional; 45 original game clips are untouched.',320,418)
if '--plates-only' in sys.argv:sys.exit(0)
W=root/('render/turn-final' if base=='canon-final' else 'render/final-turn')
grid('goal-eight','03  /  EIGHT DIRECTIONS','Same Blender mesh, identical orthographic magnification, rig at rest and original neutral light arrangement.',
     [[(W/(f'h{k}-color.png'),f'{k:03d}°') for k in row] for row in ((0,45,90,135),(180,225,270,315))],
     'Angles without a guide are rendered nonetheless. Occluded anatomy may not be uniquely determined by 2D illustrations.',318,320)
R=root/'render/old'; rows=[]
for g,a,tag in [('Head-Front','h0','FRONT'),('Head-Side','h90','PROFILE')]:
 for b in [True]:
  rows.append([(G(g),tag+'  /  OWNER'),(R/(a+'-color.png'),'PREVIOUS  /  36a7802'),(W/(a+'-color.png'),'AFTER  /  PHYSICAL SCULPT')])
# Rows from the opposite angle deliberately do not introduce an inferred authority.
rows.append([(R/'h270-color.png','OPPOSITE  /  PREVIOUS 36a7802'),(root/'render/hair1/h270-color.png','OPPOSITE  /  FIRST LOOK PASS'),(W/'h270-color.png','OPPOSITE  /  FINAL CAMERA')])
grid('goal-before-after','04  /  WHAT ACTUALLY CHANGED','Crown, rear profile, face and hair over two controlled axes; bottom row is the non-canonical opposite angle.',rows,
  'Same Cycles stage; changes are in the native meshes and their materials, not the lighting or a painted poster.',330,330)
data={'art_source_blend_sha256':hashlib.sha256((root/('delivery/Kane-R4-GoalCanon.blend' if base=='canon-final' else 'delivery/Kane-R4-GoalRefine.blend')).read_bytes()).hexdigest()}
for k,p in [('canon-clean',V/'clean'),('canon-clay',V/'clay'),('canon-overlay',V/'wire'),('eight-clean',W)]:
 data[k]=[]
 for f in sorted(p.glob('*.png')):
  with Image.open(f) as im: size=im.size;im.verify()
  data[k].append({'path':f.name,'dims':size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
 if len(data[k])!=(8 if k=='eight-clean' else 6):raise ValueError((k,len(data[k])))
(T/'goal-frame-receipt.json').write_text(json.dumps(data,indent=2)+'\n')
print('Created and validated final 26 PNG receipt; derivative boards ready.')
