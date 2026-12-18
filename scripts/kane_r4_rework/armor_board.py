"""Arrange true Blender outputs and original owner plates without repainting or rescaling each separately."""
import sys, json, hashlib
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
root=Path(sys.argv[1]);tag=sys.argv[2];S=root/'render'/tag;O=root/'work';P=root/'goal';dest=root/'delivery';motion=root/'render'/(sys.argv[3] if len(sys.argv)>3 else 'armor-excursions')
font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
brown=(22,25,32);cream=(231,227,217);faint=(177,187,205);pin=(239,188,120)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def png(path):
 im=Image.open(path);im.verify()
 return Image.open(path).convert('RGB')
def compose(title,note,rows,out):
 w=max(sum(i.width for _,i in row)+(len(row)-1)*12 for _,row in rows)+36
 h=sum(max(i.height for _,i in row)+78 for _,row in rows)+100
 im=Image.new('RGB',(w,h),brown);d=ImageDraw.Draw(im)
 d.text((18,14),title,font=font(24),fill=cream)
 d.text((18,48),note,font=font(15),fill=faint)
 y=85
 for line,row in rows:
  d.text((18,y),line,font=font(16),fill=pin);x=18
  for label,i in row:
   d.text((x,y+28),label,font=font(14),fill=cream)
   im.paste(i,(x,y+50));x+=i.width+12
  y+=max(i.height for _,i in row)+78
 im.save(out,quality=90,optimize=True,subsampling=0)
rows=[]; crops=[]; proofs=[]; rec={}
for view in ('Front','Side','Back'):
 k='Body-'+view
 f=[P/('Kane-R3-'+k+'.png'),root/'render'/'canon-final'/'clean'/(k+'.png'),S/'clean'/(k+'.png'),S/'wire'/(k+'.png'),S/'clay'/(k+'.png')]
 raw=[png(q) for q in f];size=raw[2].size;assert size==(341,512) and raw[1].size==raw[3].size==raw[4].size==size
 raw[0]=raw[0].resize(size,Image.Resampling.LANCZOS)
 rec[view]=[{ 'file':str(q.relative_to(root)),'sha256':sha(q),'pixels':list(Image.open(q).size)} for q in f]
 names=['Goal gốc','GoalCanon trước','Nắn giáp đã kiểm','Goal 38% + mesh','Clay, tắt ảnh']
 rows.append((view,list(zip(names[:3],raw[:3]))))
 proofs.append((view,[(names[i],raw[i]) for i in (0,3,4)]))
 # Fixed input coordinates for each view, repeated across all columns.
 x1,x2=(48,292) if view!='Side' else (64,276)
 crops.append((f'{view}: vai, khuỷu, ống tay',[(names[i],raw[i].crop((x1,77,x2,242)).resize(((x2-x1)*2,330),Image.Resampling.NEAREST)) for i in range(3)]))
compose('Kane • Vai và ống tay', 'Ba góc Goal, cùng pose/camera/khung. Không chỉnh ảnh render.',rows,dest/'Kane-Armor-Goal-3-Goc.jpg')
compose('Kane • Dáng giáp chi tiết', 'Cùng vùng và tỷ lệ phóng đại cho ba cột ở từng góc; không đổi camera.',crops,dest/'Kane-Armor-Chi-Tiet.jpg')
compose('Kane • Ảnh Goal đặt trực tiếp trong Blender', 'Overlay 38% của camera đã khóa; clay là chính mesh đã tắt ảnh và texture.',proofs,dest/'Kane-Armor-Overlay.jpg')
M=[]
for p in sorted(motion.glob('*.png')):
 q=png(p)
 M.append((p.stem,q))
if len(M)>=4:compose('Kane • Cử động rig gốc','Framebuffer Blender ở khung gốc, không tạo lại animation. Soi lộ cẳng tay và mép giáp.',[('NLA gốc, helmet OFF',M[:2]),('NLA gốc, helmet OFF',M[2:])],dest/'Kane-Armor-Frames.jpg')
(O/'armor-area-proof.json').write_text(json.dumps({'official_fixed_body_frames':rec,'motion_frames':[{ 'file':str(p.relative_to(root)), 'sha256':sha(p),'pixels':list(Image.open(p).size)} for p in sorted(motion.glob('*.png'))]},indent=2))
