# Kane R4 · Viền giáp RimSoft

**Một mốc chỉnh riêng, không phải chốt Goal.** Phủ lại viền đồng trên bộ giáp thật bằng các node chất liệu Blender 5.0.1. Giá trị xanh-lục/xanh-lam tăng tương đối để bớt cam đỏ, thêm chút sáng ở cạnh gò. Không sửa dáng, lưới, UV, pose, đèn, camera, da, tóc, khăn hay mũ. Ảnh Goal cùng ba camera có sẵn trong file.

![So ảnh Blender thật với Goal gốc: chính, nghiêng, lưng](rimsoft-goal.jpg)

Khoảng cách màu RGB trung vị trong mặt nạ viền vai (thấp hơn là gần màu reference hơn, **không phải % giống model**): trước 25,5 → 22,7; nghiêng 50,7 → 44,3; lưng 49,0 → 45,7. Cả ba vùng gồm mép giáp ngực/tay cũng giảm. Ảnh cũ là ảnh Body của checkpoint tóc gáy; EarWindowSoft giữ nguyên toàn bộ mesh và vật liệu thân.

**Godot:** Chuyển đúng bốn vật liệu body, giữ texture nguồn và thêm một bản PNG cho Kane_Gilt để không kẹp hue ở giới hạn glTF. Phản xạ PBR thời gian thực khác Cycles. Không sửa vị trí/normal, UV, ngón tay, rig, 17.550 buffer lấy mẫu động tác, 65 ma trận xương, 42 tập joints/weights, 21 index, 34 accessor morph. Kane-Rework.bin, texture mặt/tóc, và Vesper tách riêng đều cùng byte.

- [Ảnh, thông số và SHA](rimsoft-proof.json)
- [Chỉnh vật liệu thật](.scripts/body_trim_patina.py) · [Chuyển sang PBR Godot](.scripts/runtime_trim_grade.py) · [Đo khung Goal](.scripts/body_trim_compare.py).

Chưa khóa thiết kế: vai nhìn nghiêng/lưng vẫn thiếu mảng cong/huy hiệu như ảnh; vải cổ cần nếp bo, chưa nhập thử nghiệm nâng khăn có giao với mũ. Windows/FPS NOT_RUN. Lab riêng, không merge main/game.
