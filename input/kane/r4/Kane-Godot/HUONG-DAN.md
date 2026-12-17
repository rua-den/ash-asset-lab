# Kane R4 trong Godot 4.8

## Chạy thử

Giải nén toàn bộ ZIP. Trong Godot Project Manager, bấm **Import** và chọn **project.godot** trong thư mục **Kane-Godot**. Đợi Godot nhập tài nguyên rồi nhấn **F5**. Máy chỉ cần Godot. Các file GLB có sẵn mesh và texture, không cần cài Blender hay tiện ích bổ sung.

| Phím | Xem mẫu | Sân tập |
| --- | --- | --- |
| Tab | Vào sân tập | Về xem mẫu |
| H | Đội hoặc tháo mũ | Đội hoặc tháo mũ |
| Kéo chuột trái, cuộn | Xoay và thu phóng | Xoay và thu phóng |
| F, R | Xem cận mặt, tự xoay | — |
| ← và → | Chọn trong 45 clip | — |
| Space | Dừng hoặc phát | Nhảy |
| B, M | Chớp mắt, cười nhẹ | Chớp mắt, cười nhẹ |
| W A S D, Shift | — | Di chuyển theo camera, giữ Shift để chạy |
| J, K | — | Chém kiếm, lăn |
| Home | Về tư thế ban đầu | Về giữa sân |

Khi ở sân tập, chờ nhân vật đáp đất hoặc kết thúc động tác trước khi nhảy, lăn hay chém tiếp. Kiếm hiện ở các clip Sword. Các clip cầm đuốc, súng và lái xe chỉ có chuyển động cơ thể. Cảnh thử có va chạm mặt đất và capsule di chuyển. Game chính tự quản lý địch, sát thương, hitbox, stamina và thời điểm ra đòn.

## Đưa vào game đang có

1. Chép nguyên thư mục **KaneR4** vào gốc dự án để có đường dẫn **res://KaneR4/**. Giữ các file .import, PNG, GLB, .gd và .tscn. Chờ Godot nhập tài nguyên.
2. Game đã có controller thì thêm **Kane.tscn** làm node con của nhân vật. Gốc ở chân, cao khoảng 1,8 m, trục Y hướng lên và mặt nhìn theo +Z. Nếu game đi tới theo -Z, xoay node hình ảnh 180 độ quanh Y. Giữ nguyên hướng của collider và logic di chuyển hiện tại.
3. Để thử trong một màn khác có sàn, ánh sáng và Camera3D, có thể dùng **Player.tscn**. Scene này có CharacterBody3D, capsule và điều khiển bàn phím. Chỉ dùng một controller cho nhân vật.
4. Nếu đã có AnimationTree, tắt play_on_start trên Kane và kết nối AnimationTree với Model/AnimationPlayer. Không cho cả AnimationTree và controller thử cùng ghi lên rig.

Ví dụ trong script quản lý nhân vật có node con tên Kane

```gdscript
@onready var kane = $Kane

func _ready() -> void:
    kane.set_helmet(false)
    kane.play_clip("Idle_Loop")

func attack() -> void:
    kane.play_clip("Sword_Attack", 0.08, true)

func on_walk() -> void:
    kane.play_clip("Walk_Loop")
```

- play_clip nhận tên clip, số giây chuyển cảnh, có phát lại từ đầu hay không và tốc độ. Hàm trả về false khi tên không tồn tại. Có thể gọi cùng clip di chuyển mỗi frame. Dùng tham số thứ ba bằng true cho đòn đánh mới.
- Godot mặc định bỏ đuôi _Loop trong tên. Hàm resolve_clip nhận cả hai kiểu. Xem danh sách tên đã nhập ở QA/results.json. Với cơ chế di chuyển bằng code, dùng Roll và Sword_Attack. Hai clip đuôi _RM dành cho controller lấy chuyển động từ xương root.
- set_helmet(true) đội mũ. Mũ gắn vào cùng một Skeleton3D. Mặt, hai nhóm tóc nhỏ, tóc chính và lông mày được ẩn đồng thời. Không thay bộ xương hay khởi động lại clip.
- blink() chớp cả hai mắt. set_expression("HalfSmile", 0.7) đặt nụ cười. Các giá trị từ 0 đến 1 gồm Blink_L, Blink_R, BrowLift_L, BrowLift_R và HalfSmile. Tắt auto_blink nếu muốn tự điều khiển mí. Lông mày tự đồng bộ theo khuôn mặt.
- weapon_socket là BoneAttachment3D trên hand_r. Thay node blade nếu dùng vũ khí của game. Khi dùng AnimationTree hoặc tự điều khiển AnimationPlayer, tự cập nhật blade.visible theo trang bị. Phần tự hiện kiếm trong bản mẫu đi qua play_clip.

## Tài nguyên

| Tệp | Nội dung |
| --- | --- |
| KaneR4/Kane-R4.glb | Toàn thân, giáp, tóc, mặt, rig 65 xương và 45 clip. Có thể dùng riêng để trao đổi giữa các phần mềm 3D. |
| KaneR4/Kane-Vesper.glb | Mũ và trọng số xương tương thích với nhân vật. |
| KaneR4/Emberblade.glb | Kiếm mẫu với gốc tọa độ ở cán. |
| KaneR4/Kane.tscn | Scene hiển thị, đồng bộ biểu cảm, mũ và kiếm. |
| KaneR4/Player.tscn | Scene có điều khiển và capsule. |
| Gallery.tscn | Sân tập và giao diện xem tư thế. |
| Preview | Ảnh Blender Cycles render từ các GLB đã nhập lại, gồm cận mặt, toàn thân, đội mũ và chém kiếm. |
| QA | Kết quả kiểm tra và script chạy lại bằng Godot. |
| KaneR4/Licenses | Giấy phép và nguồn tài nguyên nền. |

Bản này chuyển từ Kane R4 Blender. Hai texture 2048 × 2048 lưu màu khuôn mặt và tóc đã bake từ shader R4. Sợi tóc mảnh, tóc con và lông mày dùng màu đỉnh. Giữ COLOR_0 khi đổi vật liệu của chúng. Khăn dùng vật liệu vải. Ánh sáng từ tranh còn một phần trong màu da và tóc, nên khi đổi đèn có thể khác bản chân dung Blender.

Độ chi tiết gốc khi lộ mặt là 180.666 tam giác. Godot được cấu hình tạo LOD lúc nhập. Hai lớp tóc mảnh được ẩn khi vượt ngưỡng khoảng cách 3,2 và 5,5 m, có thể tắt giới hạn bằng use_detail_ranges. Ở tư thế cúi sâu, tà áo và găng có thể xuyên nhẹ qua giáp. Chưa đo FPS trên máy người chơi, chưa đánh giá va chạm từng tam giác hay tích hợp với dự án game chính.

## Kiểm tra

Chạy từ thư mục có project.godot với Godot 4.8 trên PATH.

```sh
godot --headless --import
godot --headless --fixed-fps 60 --script res://QA/test.gd
```

Kết quả đạt có dòng KANE R4 PASS. Tùy chọn -- --record ở cuối lệnh thứ hai ghi lại QA/results.json. Bài thử kiểm tra rig, bề mặt, biểu cảm, hoạt động của mũ, kiếm, camera, nút bấm, điều khiển và hai nhân vật độc lập. Ảnh xem trước được dựng bằng Blender. Kiểm tra Godot chạy ở chế độ không màn hình trên Linux.
