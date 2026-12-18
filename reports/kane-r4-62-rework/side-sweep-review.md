# Kane R4 · SideSweepArc — hướng tóc mai quét thấp hơn

Ở góc nghiêng, năm lọn lớn ở giữa đỉnh giờ chạy ngang về sau trước khi rủ xuống, thay vì rơi theo một dải gần thẳng. Nắn thêm bốn lọn sau rất nhẹ. Đây là lưới Blender thật: đầu và chân lọn giữ nguyên, không thêm lọn/ảnh, không đổi chất liệu, ánh sáng, rig hay camera. Vẫn giữ CrownSweep, khăn Selvedge và khuôn mặt JawPinned/OrbitalPearl.

![Goal gốc, trước và sau; cùng khung nghiêng](side-sweep-goal.jpg)

![Chính diện và góc chân dung](side-sweep-front-portrait.jpg)

Trong ảnh đăng ký 512 px, phần giữa của năm lọn chính dịch cao 17–24 px và lùi về sau 12–21 px. Sai lệch viền nghiêng giảm **5,591 → 5,374 px**; chính diện **3,930 → 4,034 px**, gần như giữ cũ nhưng có một ít thay đổi sau thái dương. Đây chỉ là số đo viền, không phải tỉ lệ giống cả mặt. Ảnh chân dung của Goal không đi kèm thông số máy ảnh, nên khớp gần đúng. Các mảng nâu lớn và độ mịn của sợi sau tai vẫn khác rõ.

## Kiểm bằng Blender và Godot
- Blender 5.0.1: giữ nguyên 29.720 tam giác tóc chính; 860 đỉnh dịch trên 0,1 mm, độ dịch tối đa 20,45 mm. 234 mẫu động tác gốc + 9 mốc chặn sớm không sinh thêm giao với giáp, ngực và khăn trong vùng kiểm; 0/54 tia lấy mẫu xuyên tới da đầu phía sau. Không phải bằng chứng cho mọi khung hoặc mọi hướng.
- Godot 4.8: sidecar Lab, portable và ZIP giải nén sạch đều được nhập và chạy bộ thử. Tìm đúng 920 đỉnh dịch hơn 0,001 mm với sai lệch 0 mm, giữ nguyên 65 xương / 45 clip / 5 morph, 2.121 mẫu chuyển động, 572 lần đổi mũ và 468 phép kiểm riêng cho khăn. Dữ liệu mũ, vải và ánh mắt vẫn nguyên; không đổi cơ chế chơi.
- Chỉ hai vùng dữ liệu vị trí/pháp tuyến của Kane_Hair được cập nhật (thêm 628.776 byte, không tăng số tam giác). Windows native, GPU/FPS, framebuffer Godot và tích hợp vào game chính **chưa chạy**. Ảnh ở đây là Blender Cycles thật. Không khóa thiết kế hoặc merge main.

[JSON kiểm chi tiết](side-sweep-proof.json) · [Nắn lọn Blender](.scripts/side_sweep_arc.py) · [Chuyển đúng lưới sang Godot](.scripts/runtime_side_sweep.py) · [Kiểm trong Gallery](.scripts/side_sweep_probe.gd) · [CrownSweep trước](crown-sweep-review.md).
