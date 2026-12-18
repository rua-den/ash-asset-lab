# Kane R4 · LipContour — profile mắt giữ nguyên, môi đỡ gồ

Nắn thật độ sâu phần chân mũi, rãnh nhân trung và viền môi trên bằng Blender 5.0.1, dựa vào Face-Side gốc đã chồng đăng ký, **không** thêm hình phẳng hay đổi máy/đèn. Giữ lớp viền giáp RimSoft đã đạt test. Đây là bản cục bộ, không khóa mặt hay kết luận giống Goal 100%.

![Bản xem nguyên góc, trước và sau](lipcontour-goal.jpg)

Cùng camera và 66 hàng ảnh: sai lệch contour nghiêng **2.831 → 0.749 px**; riêng 19 hàng quanh môi trên **4.379 → 1.085 px**. Dáng hai góc hàm vẫn giữ như bản trước theo phép đo nét trước (4.82 px cả hai); đường tối giữa cằm chưa sửa. Không đổi mắt, tóc, mũ hoặc vải cổ. Bản thử chỉnh hàm rộng bị giữ lại vì đụng wisp và mép khăn khi lăn.

**Kiểm mặt không đội mũ:** 135 khung phủ toàn bộ 45 động tác + 99 khung dày thêm. Không xuất hiện vùng/vật tiếp xúc mới và không tăng số giao cặp ở bất kỳ khung đo. Hai khung Roll vốn ép khăn sát mặt dịch một số cặp cạnh (37→37, 275→273; không gọi nó là hết mọi giao). Chưa che/đổi kiểu hoạt động của mũ: head và mũ thay nhau hiển thị đúng như rig nguồn trong Blender và Godot. Năm biểu cảm vẫn chạy.

**Playable Lab:** Godot 4.8 Linux import bản sidecar, bản độc lập và ZIP giải nén sạch: 65 xương / 45 động tác / 5 morph, 2.121 mẫu / 572 lượt đổi mũ. Mỗi texture tóc/giáp được đối byte, 17.550 clip input/output buffers và morph deltas gốc cùng byte. Chỉ một primitive mặt + atlas mặt đổi. Không đánh giá Windows/FPS, không nhập vào game, không merge main.

[Ảnh native và kiểm nghiệm](lipcontour-proof.json) · [Chỉ nắn đúng bề mặt cục bộ](.scripts/jawlip_isolate.py) · [Kiểm nguyên rig qua NLA](.scripts/jawlip_pose_guard.py) · [Đọc đường viền trên ảnh chụp thật](.scripts/face_silhouette.py).

[Mặt khi lăn: ba cặp ảnh Blender kiểm cùng khung](lipcontour-roll.jpg). Ở góc nghiêng khung 16.775, RGB chênh tối đa 1 mức trên thang 0–255. Hai góc trước chỉ đổi một vùng nhỏ quanh môi/mũi; nếp khăn và giáp che trong động tác có sẵn, không phát sinh phần lộ mới trong ba ảnh đã kiểm.

[Lớp Goal 38% đã chồng trong Blender và clay](lipcontour-overlay.jpg).

Để lặp lại bằng file Blender RimSoft gốc: đặt hai patch của [mục nguồn](.scripts/face-deltas) vào work/ với đúng tên, sau đó chạy jawlip_isolate.py qua Blender 5.0.1, arguments thư mục lab, GoalLipContour, mouth. Kiểm tra hash ở báo cáo trước khi xuất. Không dùng mode thử nghiệm trên main hay cho rig khác.
