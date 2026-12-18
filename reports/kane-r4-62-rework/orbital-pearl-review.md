# Kane R4 · OrbitalPearl — chấm sáng nằm lại trên mắt

Ảnh Goal có ánh mắt nét, không có chấm trắng trôi khỏi bề mặt. Bản cũ có hai cụm hắt trắng nhỏ lộ khi nghiêng. Bản này nắn lại đúng **80 đỉnh sẵn có ở bề mặt chấm sáng**, không đổi con ngươi, mí, màu mắt, tóc, mặt dưới cằm hay áo giáp. Mắt chưa nhỏ bằng Goal ở mọi góc, chưa chốt thiết kế.

![Goal gốc và các khung Blender thật trước/sau](orbital-pearl-goal.jpg)

Ba góc Blender có cùng Goal/camera. Những đỉnh đổi và mọi biểu cảm gốc được xác minh độc lập; chớp hoàn toàn không lộ mống mắt/chấm sáng ở mắt đã nhắm, nửa chớp vẫn nhìn thấy mắt và độ phản chiếu nhỏ. Riêng đóng cả hai mắt lúc kiểm: 0 pixel mống mắt, 0 pixel chấm sáng.

**Runtime độc lập:** Godot 4.8 đọc đúng vị trí cả 80 đỉnh, sai lệch kiểm với mesh Blender 0 m. Chỉ thêm 1.920 byte hai stream POSITION/NORMAL cho Kane_Glint, tuyệt đối không đổi texture/giá trị chất liệu, pose, động tác hay dữ liệu blend shape. Vẫn 65 xương / 45 động tác / 5 morph; sidecar, portable và ZIP sạch đều đã qua 2.121 mẫu động tác và 572 lượt kiểm đổi mũ. Ảnh kèm là Cycles, không phải framebuffer Godot; chưa đo GPU/FPS hay chạy Windows trực tiếp.

[Bằng chứng chính xác và phạm vi](orbital-pearl-proof.json) · [Replay đúng nguồn độc lập](.scripts/reviewed_orbital_pearl_apply.py) · [Chuyển đúng 80 đỉnh vào GLB](.scripts/runtime_orbital_splice.py) · [Godot đọc lại mesh thật](.scripts/orbit_vertex_probe.gd).

Thử trong Asset Lab, không merge main hay đổi cơ chế. Giữ hình hàm JawPinned, môi LipContour và màu giáp RimSoft đã kiểm.
