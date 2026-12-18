# Kane R4 · JawPinned — Góc hàm bớt vuông, giữ profile đã kiểm

Thay vì bê nguyên bản nắn hàm rộng, giữ **73 điểm** cạnh những polygon từng va tóc/khăn, rồi giảm lực nắn dần trên lưới thật ra đến 25 mm. Từ một mẫu khuôn mặt gốc sang phần hàm bớt gãy góc, cằm giữa vẫn giữ. Không đổi camera, đèn hoặc hình gốc chồng trong Blender.

![Ba góc Blender thật, trước và sau](jawpinned-goal.jpg)

- Đường chuẩn cục bộ trước mặt: 4.82 → 2.48 px trung bình trên 22 điểm; vùng trái 10.2 → 4.2 px, phải 7.12 → 1.5 px. Profile mũi/môi giữ kết quả LipContour **0.749 px**.
- 234 mẫu Blender chạy các clip gốc với mặt hiện: không tạo cặp **bộ phận** mới, không tăng tổng điểm giao của một bộ phận trong bất kỳ mẫu nào. Các giao tại tóc đang tồn tại dời chỉ số polygon, và tổng số cặp tại tóc chính giảm. Vùng khăn áp mặt trong Roll có từ trước; ba khung thực tế không lộ thêm mảng xuyên. Không tuyên bố không có giao nào giữa hai mẫu.
- Godot 4.8 Linux: sidecar, bản độc lập và ZIP giải nén sạch đều qua 2.121 mẫu / 572 lượt đội–tháo mũ. Giữ 65 xương, 45 clip, 5 morph, mắt/biểu cảm và công tắc ẩn đầu theo mũ. Không đổi dữ liệu tóc, màu giáp/mũ hay cơ chế. Không đo FPS hoặc chạy Windows.
- **Chưa đạt Goal toàn mặt:** chỗ nối cằm giữa với cổ vẫn ra đường tối, là nhánh chẩn đoán nguồn riêng. Vẫn chưa chốt model. Không merge main/ASH REQUIEM.

[Ảnh, phạm vi và kiểm nghiệm](jawpinned-proof.json) · [mốc cố định polygon gốc](.scripts/face-deltas/jaw-pinned-guard.indices.json). Có thể replay từ RimSoft và hai patch cục bộ ở thư mục face-deltas; đặt cả guard trong work/, gọi jawlip_isolate.py với GoalJawPinned, pinned. Kiểm hash Basis và các báo cáo; không thay rig và không sửa nguồn tại chỗ.
