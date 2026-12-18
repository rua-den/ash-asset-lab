# Kane R4 · AshSideGraphite — tóc sau tai bớt ánh đồng

Đây là chỉnh vật liệu trên 13 lọn đen hiện có, không chỉnh lại hình đầu. Nhóm tóc chỉ thay ở phía nghiêng có sẹo; lọn bạc bên kia, da, khăn và giáp không đổi. Vẫn dùng lưới [SideSweepArc](side-sweep-review.md), 65 xương, 45 động tác và 5 morph.

![Goal gốc, trước và sau dưới cùng ánh sáng](ash-graphite-goal.jpg)

Ở mảng tóc sau bên, màu RGB trung vị **63/51/55 → 52/47/50** (Goal **38/33/33**). Ở mảng trên, **67/54/59 → 55/48/53** (Goal **45/39/40**). Bản vẫn sáng hơn Goal và vài lọn còn dày, không phải bản duyệt cuối. Kiểm tra dưới **cùng một bộ đèn trắng khác**, mảng sau thay **90/85/92 → 77/76/82**; màu trung vị da và lọn bạc ở hình chính diện giữ nguyên. Đèn trong file Blender làm việc không bị đổi.

![Chính diện và nghiêng: hai bản cùng đèn trắng kiểm tra](ash-graphite-neutral.jpg)

- **Blender 5.0.1:** 208 mảng dữ liệu hình học gốc, 32 phần có skin và 11 camera kiểm khớp từng giá trị với bản trước. Chỉ thêm màu theo điểm trên mái tóc chính.
- **Godot 4.8:** Lab, portable và ZIP giải nén sạch đều đọc lớp màu nền tuyến tính, đúng 1.084 điểm đổi màu; sai khác tối đa 0,003906 trên thang 0–1 (xấp xỉ một bước màu 8 bit khi nhập). 29.720 tam giác tóc và một surface gốc, không thêm mesh. Mọi dữ liệu lưới/xương/động tác cũ giữ nguyên, gồm 2.121 mẫu chuyển động, 572 lần đổi mũ, 468 lần kiểm riêng khăn.
- Hiệu ứng phát sáng do Blender trộn **không chuyển sang Godot**; chỉ xác minh lớp màu nền lúc nhập. Framebuffer Godot, Windows native và FPS **chưa chạy**. Ảnh so sánh ở đây là ảnh thực từ Blender. Không merge main, không khóa tạo hình.

[Kiểm chi tiết](ash-graphite-proof.json) · [Chỉnh màu Blender](.scripts/ash_side_glaze.py) · [Chuyển màu xuống Godot](.scripts/runtime_ash_vertex_color.py) · [Kiểm thật trong Gallery](.scripts/ash_color_probe.gd).
