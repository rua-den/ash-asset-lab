"""Assemble exact material-only candidate proof after the real native Blender and Godot checks."""
from pathlib import Path
from PIL import Image
import hashlib,sys,json,zipfile,numpy as np
R=Path(sys.argv[1]);W=R/'work';D=R/'delivery';P=R/'render'
scope='NapeLustreSoft';A=P/'eye-final-helmet'/'clean';B=P/'lustre-final-helmet'/'clean'
read=lambda n:json.loads((W/n).read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
art=read('nape-lustre-evidence.json');native=read('stage-GoalNapeLustreSoft.json');rig=read('check-lustre-final.json');rt=read('lustre-pristine.json')
par=read('lustre-motion-vs-eye.json');atlas=read('nape-lustre-runtime-scope.json');skin=read('rear-rays-lustre-final.json')
assert native['blend_sha256']==rt['blender_sha256']==sha(D/'Kane-R4-GoalNapeLustreSoft.blend')
assert par['runtime_sha256']==rt['glb_sha256']==atlas['candidate_glb'] and par['primitive_position_buffers_changed']==0 and par['untouched_animation_sampler_buffers']==17550
assert rt['fresh_temp_path_was_new_before_import'] and rt['native_godot_4_8_f5_smoke']['status']=='PASS'
assert scope+'Orbit' in art['other_angles_change'] and art['other_angles_change'][scope+'Orbit']['0']['max_channel_units']<=1
assert all(rig['unchanged'].values()) and (rig['bones'],rig['actions'],rig['morph_count'])==(65,45,5) and skin['skin_hits']==0
he={}
for f in ('Face-Front.png','Face-Side.png'):
 a,b=(Image.open(x/f).convert('RGB') for x in (A,B));assert a.size==b.size==(416,416)
 p=np.abs(np.asarray(a,'i2')-np.asarray(b,'i2')).max(2);v,q=np.where(p>4)
 he[f]={'size':a.size,'old':sha(A/f),'new':sha(B/f),'changed_rgb_pixels':int((p>0).sum()),'max_rgb_change':int(p.max()),'pixels_with_change_gt4':int((p>4).sum()),'significant_bounds':list(map(int,(q.min(),v.min(),q.max(),v.max()))) if len(q) else None}
ph=sorted((P/'LustreProof').glob('*/*.png'))+sorted(B.glob('*.png'))
assert len(ph)==5,len(ph)
source_photos=[]
for f in ph:
 with Image.open(f) as im: size=im.size;im.verify()
 source_photos.append({'file':str(f.relative_to(P)),'sha256':sha(f),'pixels':size})
bundle={'root_scope':'ASH Asset Lab only; no game integration or main','source_head':'1c07280f56977b6be442389fcac3024d5b05e51d','real_camera_patches':art,'native_paint':native,'actual_blender_registered_plates':source_photos,'helmet_check':he,'rig_source_parity':rig,'raw_runtime_bytes':par,'runtime_only_hair_albedo_diff':atlas,'real_portable_test':rt,'limits':['Native 5.0.1 CPU and Godot 4.8 Linux. No Windows native, hardware FPS or screenshot shell GUI.','Measurements only on a few native cap region coordinates and matching owner Body-Back pixels. Not a whole-model art rating.','Unchanged coarse lock shapes remain different from the drawing.']}
M=W/'lustre-proof.json';M.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n')
files=ph+[P/k/f'h{x}-color.png' for k in ('StableEyeOrbit','NapeLustreSoftOrbit','NapeLustreOrbit') for x in (0,90,180,225)]
Q=D/'Kane-NapeLustre-17-Anh-Blender.zip'
with zipfile.ZipFile(Q,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 z.write(M,M.name)
 for p in files:z.write(p,str(p.relative_to(P)).replace('/','_'))
with zipfile.ZipFile(Q) as Z:assert len(Z.namelist())==18 and Z.testzip() is None
m=art['rgb_fixed_patch_measurements']
def row(k,n):return m[k]['candidate'][n]['median_rgb_distance_to_owner']
x=lambda k:row(k,'StableEyeOrbit');y=lambda k:row(k,'NapeLustreSoftOrbit')
b0=np.mean([x(k) for k in m]);b1=np.mean([y(k) for k in m])
T=f"""# Kane R4 • Màu lớp tóc dưới gáy

Ở góc sau, phần tóc sát gáy bị thành một mảng đen phẳng. Thử nắn mesh trước nhưng lộ một điểm da đầu; sau khi che lại thì phần tối vẫn không đẹp hơn, nên **giữ nguyên toàn bộ mesh EyeHood**. Dùng lớp màu cục bộ trên chính vỏ tóc có sẵn. Giữ nguyên đèn, camera, bảng màu giáp, 65 xương và 45 clip. Không chiếu ảnh lên model thay tóc.

![Goal thật và hai phương án màu dưới tóc](lustre-compare.jpg)

Chọn **NapeLustreSoft**: ở patch trung tâm 4.303 pixel đúng góc sau, median Goal [27,23,26], EyeHood [19,14,17], bản mới [27,22,25]. Khoảng cách median RGB **{x('lower_central'):.2f}→{y('lower_central'):.2f}**, trung bình bốn patch **{b0:.2f}→{b1:.2f}**. Phương án đậm hơn tiệp nếp sâu nhất nhưng làm vùng kế bên sáng quá. Góc chính diện không có pixel nào đổi quá 1 đơn vị RGB. Góc 225° là hình chụp model thật để soi, không có ảnh Goal gốc riêng. Lọn tóc dưới vẫn dày hơn tranh, chưa chốt art.

[Goal thật chồng vào camera 38%](lustre-raw/registered/wire.png) · [Clay tắt vật liệu](lustre-raw/registered/clay.png) · [bản màu sạch](lustre-raw/registered/clean.png) · [QA và mã kiểm](lustre-proof.json).

Bản F5 chỉ thay dữ liệu ảnh **KaneHair** trong GLB (đã kiểm byte mọi thuộc tính mesh, ảnh da, material, xương và animation). Godot 4.8 Linux sidecar/portable/fresh đều chạy: **65 xương, 45 động tác, 5 morph, 2.121 mẫu, 572 lần đổi mũ**. Không phải benchmark FPS hay test Windows; không merge main và không nhập game ASH REQUIEM.

- Blender SHA-256 `{rt['blender_sha256']}`
- ZIP SHA-256 `{rt['zip_sha256']}`
- GLB SHA-256 `{rt['glb_sha256']}`
"""
(W/'lustre-review.md').write_text(T)
print('Verified cap atlas plus actual design photos',atlas['scope_atlas_texels'],rt['zip_sha256'],rt['blender_sha256'],[(k,q['pixels_with_change_gt4']) for k,q in he.items()])
