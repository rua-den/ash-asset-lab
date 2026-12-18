# Kane R4 • Mí và lông mày

Chỉ sửa phần hình hốc mắt/mí và lông mày trong đúng rig R4. Nắn filament lông mày có sẵn theo chính diện/nghiêng, dời iris và glint thật 3 mm về trước, cho da quanh hốc đi theo và mí trên hơi rủ. Không đổi đèn, camera hoặc palette. Bản thử dời iris riêng mà không nắn mí thì mắt vẫn mở quá và lộ một điểm sáng ở góc nghiêng khi nhắm cả hai; không chọn.

![Lông mày thật: Goal, SideWave, BrowClean](eyehood-brow.jpg)

![Goal, đã nắn lông mày, nắn thêm mí](eyehood-goal.jpg)

- Độ lệch vùng lông mày được khoanh từ ảnh Goal: **1.845→0.849 px** chính diện, **0.967→0.680 px** nghiêng. Iris theo vật liệu ở góc nghiêng x145.5→142.0, tâm nét vẽ gốc khoảng x135; còn lệch. Chính diện thấy 973→967 pixel của vùng vật liệu iris; bản chỉ dời hốc mở rộng lên 1.025 pixel nên bị loại. Đây là phép đo phạm vi nhỏ, không phải % giống.
- 9 trạng thái morph native: nghỉ, hai bên nửa / hết nháy, nháy hai bên, nhướng hai bên và cười. Từng mắt nhắm hết không lộ iris; hai mắt cùng nhắm thì iris lẫn glint còn 0 pixel ở hai góc đo của bản chọn. Bộ xương, toàn bộ khóa và 5 morph không đổi.
- [Goal chồng thật 38%, clay và ảnh sạch](eyehood-overlay.jpg) · [raw, mắt, test và hash](eyehood-proof.json). Đội mũ: hai góc 416×416 khớp tuyệt đối RGB trước/sau; giữ % alpha của Goal gốc. Không dùng thay lớp giáp/tóc đã kiểm.

F5 ở `input/kane/r4/Kane-Godot/project.godot`, Godot 4.8. Sidecar và bản ZIP tách ra mở từ cache trống: **65 xương, 45 động tác, 5 morph, 2.121 mẫu, 572 lần đổi đội mũ**, toàn bộ 17.550 buffer animation và weight/bind/indices/morph không đổi. Positions/normals chỉ đổi ở Face và Brows; face atlas được bake lại, hair atlas/PBR giữ cùng byte. Không test Windows hoặc GPU/FPS. Không merge main, không nhúng vào ASH REQUIEM, chưa chốt art.

- Blender SHA-256 `f2798c571376f15aac970baeaa329ee3870f784135ec9b97171a1ae40acc83b0`
- ZIP SHA-256 `98aa46de1332d2e45ace28e757ac5cbecacbd1e565b5cfab844e582f1767c05c`
- GLB SHA-256 `4fd9990bb734f4a7ae1dbe8c0404c8afe4db547d69364cf5d2b81dea9cfc1cab`
