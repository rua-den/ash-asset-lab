"""Native ear-window release receipt only after artistic, geometry, helmet and clean Lab runtime checks."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys,json,hashlib,numpy as np,zipfile
R=Path(sys.argv[1]);P=R/'render';D=R/'delivery';W=R/'work'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda n:json.loads((W/n).read_text());F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
stage=read('stage-GoalEarWindowSoft.json');F5=read('ear-pristine.json');p=read('ear-runtime-vs-lustre.json');rig=read('check-ear-final.json')
A=P/'lustre-final-helmet'/'clean';H=P/'ear-final-helmet'/'clean';O=P/'EarWindowSoft'
scope=read('ear-runtime-scope.json');native=read('ear-window-actual-evidence.json');scalp=read('rear-rays-EarWindowSoft.json')
assert F5['native_godot_4_8_f5_smoke']['status']=='PASS' and F5['fresh_temp_path_was_new_before_import']
assert scope['all_actual_face_and_brows_geometry_byte_identical'] and scope['candidate_glb']==p['runtime_sha256']==F5['glb_sha256']
assert stage['blend_sha256']==F5['blender_sha256']==sha(D/'Kane-R4-GoalEarWindowSoft.blend')
assert p['untouched_animation_sampler_buffers']==17550 and rig['actions']==45 and rig['morph_count']==5 and rig['bones']==65 and all(rig['unchanged'].values())
assert scalp['skin_hits']==0 and scalp['surface_hits']==54
for v in native['contact']['EarWindowSoft'].values():assert v['new_polygon_pair_ids']==0
helm={}
for f in ('Face-Front.png','Face-Side.png'):
 a,b=(Image.open(p/f).convert('RGB') for p in (A,H));assert a.size==b.size==(416,416)
 x=np.abs(np.asarray(a,'i2')-np.asarray(b,'i2')).max(2)
 yy,xx=np.where(x>4)
 helm[f]={'exact_RGB_delta_pixels':int((x>0).sum()),'max_rgb_channel_delta':int(x.max()),'above4_pixels':int((x>4).sum()),'sha256_before':sha(A/f),'sha256_new':sha(H/f),'significant_diff_rect':list(map(int,(xx.min(),yy.min(),xx.max(),yy.max()))) if len(yy) else None}
(W/'ear-final-helmet-pixel.json').write_text(json.dumps(helm,indent=2))
assert all(x['above4_pixels']==0 for x in helm.values()),helm
labels=[('Face-Side','Head-Side','Nghiêng • mở vành tai thật'),('Face-Front','Head-Front','Mặt chính • giữ mặt và mái bạc'),('Portrait','Portrait','Chéo • camera khớp gần đúng')]
im=Image.new('RGB',(1380,1245),'#161923');d=ImageDraw.Draw(im)
d.text((18,10),'Kane • Kiểm cửa vành tai trong Blender',font=F(28),fill='#f9e0bf')
d.text((18,57),'Goal gốc | Goal chồng 38% + lưới | clay không ảnh | model sạch. Cùng camera.',font=F(16),fill='#bcc8d9')
for i,(k,r,l) in enumerate(labels):
 y=90+i*377;d.text((17,y),l,font=F(16),fill='#eec897')
 for j,p0 in enumerate([R/'goal'/f'Kane-R3-{r}.png']+[O/m/(k+'.png') for m in ('wire','clay','clean')]):
  q=ImageOps.contain(Image.open(p0).convert('RGB'),(328,328),Image.Resampling.LANCZOS)
  sx=18+343*j+(328-q.width)//2
  im.paste(q,(sx,y+32+(328-q.height)//2))
im.save(D/'Kane-EarWindow-Overlay-Clay.jpg',quality=91,optimize=True)
shots=sorted(O.glob('*/*.png'))+sorted(H.glob('*.png'));assert len(shots)==11,len(shots)
records=[]
for q0 in shots:
 with Image.open(q0) as x: wh=x.size;x.verify()
 records.append({'relative':str(q0.relative_to(P)),'size':wh,'asset_sha256':sha(q0)})
J={'source_branch':'1f3aeb667a0b8e0f2863f11213901b4d5c9103a4','geometry':stage,'rig':rig,'eye_window':native,'native_scalp_clearance':scalp,'actual_blender_photos':records,'motion_and_buffers':p,'scope':scope,'f5':F5,'actual_helmet_comparison':helm,'limits':'This is a visible local improvement only. No owner final likeness/art lock; no Windows/FPS; original art only has one authoritative profile.'}
j=W/'ear-final-proof.json';j.write_text(json.dumps(J,indent=2,ensure_ascii=False)+'\n')
Z=D/'Kane-EarWindow-11-Anh-Blender.zip'
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 z.write(j,j.name)
 for v,q0 in zip(records,shots):z.write(q0,v['relative'].replace('/','_'))
with zipfile.ZipFile(Z) as z:assert len(z.namelist())==12 and z.testzip() is None
rr=native['actual_readings'];other=rr['EarWindowFirm']['currently_visible_in_overlap']
r0=rr['EyeHood']['currently_visible_in_overlap'];r1=rr['EarWindowSoft']['currently_visible_in_overlap'];total=rr['EarWindowSoft']['overlap_pixels_native_ear_and_manual_owner']
helmet_exact='Hai ảnh Blender đội mũ 416×416 trùng từng pixel RGB với bản màu gáy.' if all(q['exact_RGB_delta_pixels']==0 for q in helm.values()) else f"Ảnh đội mũ: mỗi kênh RGB thay đổi tối đa {max(q['max_rgb_channel_delta'] for q in helm.values())} đơn vị; không pixel nào đổi quá 4."
desc=f"""# Kane R4 • Mở vành tai ở góc nghiêng

Ảnh Goal có vành tai thấy rõ. Bản đang giao đã đặt mesh tai gần đúng, nhưng ba lọn tóc đè phần trên. Bản **EarWindowSoft** giữ nguyên tai và mặt thật, cuộn nhẹ ba lọn và sợi con theo camera nghiêng gốc để vành tai thoáng hơn. Bản mạnh hơn cho vùng tóc ngang tai gắt hơn và không thấy thêm tai, nên loại.

![So thật ba góc: Goal, trước, mở nhẹ, mở mạnh](earwindow-goal.jpg)

Trong vùng tai thật cùng nằm trong đường nét tai ảnh Goal, thấy **{r0:,} / {total:,} → {r1:,} / {total:,} px** ({r0/total*100:.1f}% → {r1/total*100:.1f}%). Bản mạnh chỉ {other:,} px. Đây là vùng vành tai đo, không phải phần trăm giống mặt. Gốc vành tai và thái dương còn khác nét vẽ ở độ mềm đường luồn tóc; không thay hình tai để đánh lừa phép đo.

[Goal 38% chồng khung và clay](earwindow-overlay.jpg) · [ảnh thật, biểu mẫu kiểm và mã file](earwindow-proof.json). Scalp 0/54 mẫu lộ da đầu; không có polygon giao mới giữa phần tóc đổi và khăn/giáp ở **234 khung kiểm** của clip gốc. {helmet_exact}

Godot 4.8 F5 từ folder giải nén sạch: 65 xương, 45 động tác, 5 morph, 2.121 mẫu, 572 lần đội/tháo mũ. Byte position/normal đổi đúng ba thành phần tóc; ảnh tóc bake lại, mặt/skin/PBR/giáp giữ nguyên. 17.550 buffer animation và cùng boot gốc. Không test Windows hay GPU/FPS. Lab riêng, chưa nhập game hoặc merge main.

- Blender SHA-256 `{F5['blender_sha256']}`
- ZIP SHA-256 `{F5['zip_sha256']}`
- GLB SHA-256 `{F5['glb_sha256']}`
"""
(W/'earwindow-review.md').write_text(desc)
print('Signed original runtime, local 234 sample contact, 11 photographs',F5['zip_sha256'],F5['glb_sha256'],F5['blender_sha256'],helm)
