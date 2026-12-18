# Kane R4 • Sửa giáp có kiểm chuyển động

Đây là mốc đối chiếu Asset Lab, không phải chốt thiết kế hoặc tích hợp vào ASH REQUIEM. Goal chính thức vẫn là sáu ảnh owner. Các ảnh góc suy diễn từ gói trước không phải Goal mới.

## Kết quả đi tới mốc này

Bản rộng nhất nâng vai gần Goal nhưng làm tấm vai/tấm ngực và khăn vướng ở các clip gốc. Bản bảo vệ va chạm đầu tiên qua kiểm chuyển động và Godot, nhưng ảnh chụp thật cho thấy viền bị gợn. Bản sau chỉ dịch vùng cho phép, giới hạn mức thay đổi theo chiều dài cạnh mesh và giữ liền các vòng viền. Cuff gần Goal rõ hơn. Giáp vai không đạt cánh nhọn và cao của mẫu; ép dáng nhiều hơn với cách cố định trọng lượng xương hiện tại làm hỏng những clip cũ.

## Cách xem ảnh

- `Bản màu`: ba góc của Goal cùng một pose và camera đăng ký như bản trước.
- `Overlay`: ảnh Goal 38% thật trong camera Blender và mesh wire; cạnh là chính mesh theo vật liệu clay và tắt ảnh. Không dán hình lên nhân vật.
- `Các khung chuyển động`: khung gốc trong Blender đánh, đấm, nhảy, lăn; riêng ảnh Godot là NOT_RUN, vì môi trường chỉ chạy test headless.

## Giới hạn

Semantic pixel contours chỉ là sai số của từng vùng ở khung cố định, không dùng để tuyên bố phần trăm giống toàn bộ nhân vật. Viền vai/độ mở tóc, hướng chồng các tấm giáp và khuôn phía sau vẫn cần owner duyệt; ảnh minh họa không quyết định cấu tạo 3D ở góc khuất. Các lần kiểm chỉ bao phủ pose đã lấy mẫu, và phần giao lắp đã có của asset vẫn tồn tại. Chưa test Windows thật, phần cứng iGPU/GPU hay FPS; không đổi main/game, không đổi clip chính, cơ chế chiến đấu hoặc model trang bị.

## Ảnh và số đo

![Goal gốc, GoalCanon và ArmorPlay](armor-play-body.jpg)
[Phóng cùng vùng để soi vai/lớp viền](armor-play-detail.jpg) · [Ba góc với Goal 38% và clay](armor-play-overlay.jpg) · [Động tác gốc](armor-play-motion.jpg) · [Thử vật liệu độc lập](armor-play-material.jpg)

| Góc | Mép vai (px) | Mép vùng ống tay (px) | Thép (sai khác RGB) | Viền (sai khác RGB) |
| --- | ---: | ---: | ---: | ---: |
| Front | 20.18 → 19.90 | 5.66 → 4.27 | 14.43 → 11.67 | 18.55 → 10.31 |
| Side | 8.60 → 8.51 | 12.28 → 11.99 | 10.30 → 7.23 | 48.96 → 38.19 |
| Back | 19.25 → 19.06 | 4.36 → 2.96 | 14.21 → 6.78 | 28.65 → 33.54 |

Hai cột hình đo sai khác biên ngoài ở pose/camera cố định. Số RGB là khoảng cách giữa màu trung vị tại **cùng pixel** trong vùng có nhãn giáp vai. Viền phía sau vẫn lệch hơn (83 điểm RGB tương ứng); vai cao và nhọn trong Goal vẫn chưa dựng sát. Bản thử kéo vai mạnh giảm sai số Front/Back nhiều hơn, nhưng ngay ở pose Goal đã tăng tiếp giáp khăn/ngực, không đưa vào F5. Xem mốc hold tại [thử nghiệm giáp](kane-armor-stage.md).

## Kiểm nghiệm và mở bản thử

Blender **5.0.1** giữ nguyên 31 mesh skinned, 65 xương, 45 Action/NLA, 5 morph mặt và khả năng tháo mũ. Mesh này qua **135** kiểm tiếp giáp trong Blender trên cả 45 clip; ở cùng hình học trước đổi vật liệu đã có **70** ca combat và **120** ca dày. Không phát hiện cặp tiếp giáp mới/tăng trong những mẫu kiểm; không có thay đổi trục tay/vai. Tất cả **17.550** buffer keyframe có nội dung giống nguyên bản. Chỉ là các mẫu kiểm, không chứng nhận không giao lắp ở mọi thời điểm.

Godot **4.8** đã import cả branch sidecar lẫn bản ZIP giải nén vào thư mục mới không có cache; F5 smoke qua **2.121** mẫu chuyển động và **572** lần đổi trạng thái mũ. Trên nhánh này mở `input/kane/r4/Kane-Godot/project.godot`, bấm F5. Chưa test trên Windows thật hay FPS.

**Hash:** Blender `92b83e451e4b8cc912018c4d3acc35ae39683dd84990d8087b1e8a58e2ef0aed`; ZIP `06b9df37aeb4648179d2d2280863861da36ac5b908b908a791736b4f848d52c4`; GLB trong ZIP `efe82d86863da46ae6c399242cd2e28a381eca30be69a63f56d64a94a4edd497`. [Biên bản máy và đầy đủ SHA ảnh](kane-armor-play-proof.json).


**[Mở đủ 6 góc Goal chính thức, vòng quay 8 góc và SHA của 30 ảnh Blender](armor-play-gallery.md).**
