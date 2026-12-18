"""Evidence of the selected two-camera eye / brow refinement, separated from render or runtime claims."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import zipfile,json,hashlib,numpy as np,sys
R=Path(sys.argv[1]);W=R/'work';D=R/'delivery';P=R/'render';X=P/'EyeHood'
H=P/'eye-final-helmet'/'clean';Prior=P/'side-final-helmet'/'clean'
read=lambda n:json.loads((W/n).read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();font=lambda a:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',a)
source=read('stage-GoalEyeHood.json');rig=read('check-eyefinal.json');runtime=read('eye-pristine.json');delta=read('eye-motion-vs-side.json')
scope=read('eye-runtime-scope.json');eye=read('orbital-evidence-EyeHood.json');brow=read('brow-proof-BrowClean.json')
assert all(rig['unchanged'].values()) and rig['bones']==65 and rig['actions']==45 and rig['morph_count']==5
assert runtime['fresh_temp_path_was_new_before_import'] and runtime['native_godot_4_8_f5_smoke']['status']=='PASS'
assert source['blend_sha256']==runtime['blender_sha256']==sha(D/'Kane-R4-GoalEyeHood.blend')
assert runtime['glb_sha256']==scope['candidate_scope_sha']==delta['runtime_sha256'] and delta['untouched_animation_sampler_buffers']==17550
assert scope['texture_sha_prev_after']['RW-KaneHair.jpg'][0]==scope['texture_sha_prev_after']['RW-KaneHair.jpg'][1]
assert scope['PBR_material_objects_exact_equal']
natives=[(k,read(f'native-face-motion-{k}.json')) for k in ('SideWave','BrowClean','EyeDepth','EyeHood')]
for k,M in natives:
 a=M['values']
 for v in ['Face Front','Face Side']:
  assert not any(a['both_closed'][v]['amber_material_visible_raster_px'])
  if k!='EyeDepth': assert a['both_closed'][v]['native_glint_material_visible_px']==0
  # The rejected depth-only trial leaks one side glint when both lids close, recorded as evidence rather than ignored.
 assert a['blink_left']['Face Front']['amber_material_visible_raster_px'][1]==0 and a['blink_right']['Face Front']['amber_material_visible_raster_px'][0]==0
 assert a['blink_left']['Face Side']['amber_material_visible_raster_px']==[0]
hew={}
for name in ('Face-Front','Face-Side'):
 file=name+'.png';old=Prior/file;new=H/file
 a,b=(Image.open(w).convert('RGB') for w in (old,new))
 assert a.size==b.size==(416,416)
 t=np.asarray(a,dtype='i2');u=np.asarray(b,dtype='i2');h=np.max(abs(t-u),axis=2)
 yy,xx=np.where(h>0)
 hew[name]={'resolution':list(a.size),'prevsha':sha(old),'sha':sha(new),'changed_RGB_pixels':int(np.sum(h>0)),'max_chan_delta':int(h.max()),'changed_bounds_px': [int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())] if h.max() else None}
(W/'eye-helmet-pixel-proof.json').write_text(json.dumps(hew,indent=2)+'\n')
assert all(q['changed_RGB_pixels']==0 for q in hew.values()),hew
views=[('Face-Front',R/'goal'/'Kane-R3-Head-Front.png','Mặt chính'),('Face-Side',R/'goal'/'Kane-R3-Head-Side.png','Góc nghiêng chính thức'),('Portrait',R/'goal'/'Kane-R3-Portrait.png','Chéo chính thức • dáng camera khớp gần đúng')]
out=Image.new('RGB',(1352,1162),'#171b24');canvas=ImageDraw.Draw(out)
canvas.text((18,11),'Kane • Nắn hốc mắt và lông mày',fill='#f2e1cb',font=font(27))
canvas.text((18,52),'Goal gốc | Trong Blender chồng Goal 38% + lưới | Clay tắt ảnh | Model sạch. Camera / đèn cố định.',fill='#b8c3d1',font=font(16))
for r,(name,p,lab) in enumerate(views):
  y=84+355*r;canvas.text((17,y),lab,font=font(16),fill='#efbe85')
  for j,path in enumerate([p]+[X/k/(name+'.png') for k in ('wire','clay','clean')]):
   im=ImageOps.contain(Image.open(path).convert('RGB'),(315,322),Image.Resampling.LANCZOS);out.paste(im,(18+332*j+(315-im.width)//2,y+25+(322-im.height)//2))
out.save(D/'Kane-EyeHood-Overlay-Clay.jpg',quality=91,optimize=True)
images=sorted(X.glob('*/*.png'))+sorted(H.glob('*.png'))
assert len(images)==11,len(images)
photos=[]
for p in images:
 with Image.open(p) as i: dim=i.size;i.verify()
 photos.append({'name':str(p.relative_to(P)),'sha256':sha(p),'size':dim})
report={'start_commit':'f1b515b2701a0c886128795862e15cd09ac2f74d','shape':source,'edited_brows':read('stage-GoalBrowClean.json'),'blender_rig_keep':rig,'registered_eye':eye,'registered_brow':brow,'all_real_photos':photos,'exact_helmet_RGB_comparison':hew,'face_pose':dict(natives),'unchanged_native_runtime_motion':delta,'exact_runtime_scope':scope,'fresh_F5_proof':runtime,'scope':'Serious art checkpoint only, no art approval, no main or game integration, Windows FPS NOT_RUN.'}
J=W/'eyehood-proof.json';J.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
F=D/'Kane-EyeHood-11-Anh-Blender.zip'
with zipfile.ZipFile(F,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as Z:
 Z.write(J,J.name)
 for rt,p in zip(photos,images):Z.write(p,rt['name'].replace('/','_'))
with zipfile.ZipFile(F) as z:assert z.testzip() is None and len(z.namelist())==12
row=brow['Front'];a=row['SideWave']['dist_brow_to_goal_mean_px'];b=row['BrowClean']['dist_brow_to_goal_mean_px']
row1=brow['Side'];c=row1['SideWave']['dist_brow_to_goal_mean_px'];e=row1['BrowClean']['dist_brow_to_goal_mean_px']
text=f"""# Kane R4 • Mí và lông mày

Chỉ sửa phần khẩu hình mắt/mí và lông mày trong đúng rig R4. Nắn filament lông mày có sẵn theo chính diện/nghiêng, dời iris và glint thật 3 mm về trước, cho da quanh hốc đi theo và mí trên hơi rủ. Không đổi đèn, camera hoặc palette. Bản thử dời iris riêng mà không nắn mí thì mắt vẫn mở quá và lộ một điểm sáng ở góc nghiêng khi nhắm cả hai; không chọn.

![Lông mày thật: Goal, SideWave, BrowClean](eyehood-brow.jpg)

![Goal, đã nắn lông mày, nắn thêm mí](eyehood-goal.jpg)

- Độ lệch vùng lông mày được khoanh từ ảnh Goal: **{a:.3f}→{b:.3f} px** chính diện, **{c:.3f}→{e:.3f} px** nghiêng. Iris theo vật liệu ở góc nghiêng x145.5→142.0, tâm nét vẽ gốc khoảng x135; còn lệch. Chính diện thấy 973→967 pixel của vùng vật liệu iris; bản chỉ dời hốc mở rộng lên 1.025 pixel nên bị loại. Đây là phép đo phạm vi nhỏ, không phải % giống.
- 9 trạng thái morph native: nghỉ, hai bên nửa / hết nháy, nháy hai bên, nhướng hai bên và cười. Từng mắt nhắm hết không lộ iris; hai mắt cùng nhắm thì iris lẫn glint còn 0 pixel ở hai góc đo của bản chọn. Bộ xương, toàn bộ khóa và 5 morph không đổi.
- [Goal chồng thật 38%, clay và ảnh sạch](eyehood-overlay.jpg) · [raw, mắt, test và hash](eyehood-proof.json). Đội mũ: hai góc 416×416 khớp tuyệt đối RGB trước/sau; giữ % alpha của Goal gốc. Không dùng thay lớp giáp/tóc đã kiểm.

F5 ở `input/kane/r4/Kane-Godot/project.godot`, Godot 4.8. Sidecar và bản ZIP tách ra mở từ cache trống: **65 xương, 45 động tác, 5 morph, 2.121 mẫu, 572 lần đổi đội mũ**, toàn bộ 17.550 buffer animation và weight/bind/indices/morph không đổi. Positions/normals chỉ đổi ở Face và Brows; face atlas được bake lại, hair atlas/PBR giữ cùng byte. Không test Windows hoặc GPU/FPS. Không merge main, không nhúng vào ASH REQUIEM, chưa chốt art.

- Blender SHA-256 `{runtime['blender_sha256']}`
- ZIP SHA-256 `{runtime['zip_sha256']}`
- GLB SHA-256 `{runtime['glb_sha256']}`
"""
(W/'eyehood-review.md').write_text(text.replace('khẩu hình mắt/mí','hình hốc mắt/mí'))
print('EyeHood exact signed release details',[(k,v) for k,v in runtime.items() if k!='native_godot_4_8_f5_smoke'])
