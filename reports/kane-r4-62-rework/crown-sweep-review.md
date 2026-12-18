# Kane R4 · CrownSweep — đưa bốn lọn tóc thật về đúng đỉnh

Chỉnh riêng bốn ống tóc trên góc phải phía trên. Các sợi đã có trong bản R4, không thêm ảnh, không đổi ánh sáng, màu, khuôn mặt hay tóc bạc. Nắn ngọn bớt bay khỏi khối tóc bằng cùng một phép nắn nhẹ cho cả ống, để các mặt không bị xoắn lộn.

![Goal, Selvedge và CrownSweep, cùng camera](crown-sweep-goal.jpg)

**Đọc hình:** góc chính diện thấy mép tóc trên gọn hơn. Ở khung chuẩn 512 px, ba điểm trên đỉnh lệch 43/29/62 px trước khi sửa, nay còn 5/2/19 px. Sai lệch viền chính diện trung bình 4.241 → 3.930 px; độ phủ tăng nhẹ .94032 → .94086. Sai số này là phép đo viền, **không phải phần trăm giống cả gương mặt**. Tóc chính vẫn còn các mảng lớn/cứng hơn Goal; nghiêng và 3/4 chưa đạt tranh. Góc 3/4 là phối cảnh đăng ký gần đúng.

**Kiểm thật:** Blender 5.0.1, 234 mẫu động tác gốc và 9 khung kiểm ngắn, không sinh thêm điểm chạm ở vùng tóc/giáp/khăn được kiểm. Còn 0/54 tia thấy da đầu ở bộ mẫu cố định. Ảnh kèm là framebuffer Cycles thật. Trong Godot 4.8, sidecar, portable và ZIP giải nén sạch đều đọc đúng 228 đỉnh đã đổi (sai 0 mm), giữ 9.240 tam giác tóc và kiểm đủ 65 xương / 45 động tác / 5 morph. Giữ 2.121 mẫu chuyển động, 572 lần đổi mũ, 468 phép kiểm nếp khăn và 80 đỉnh ánh mắt. Thêm 114.912 byte cho hai stream hình học; vật liệu, rig, nếp khăn và hành vi không thay đổi.

Chưa chạy Windows native, GPU/FPS, framebuffer màn hình Godot hoặc tích hợp game chính. Không khóa thiết kế hay merge main.

[Chi tiết native và runtime](crown-sweep-proof.json) · [Code nắn tóc](.scripts/loose_wisp_corridor.py) · [Code đưa đúng mesh vào Godot](.scripts/runtime_wisp_splice.py) · [Nếp khăn Selvedge và gallery phiên bản trước](selvedge-gallery.md).
