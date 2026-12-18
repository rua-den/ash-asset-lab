# Kane R4 • Nắn mái thật, giữ nguyên rig

**Bản Lab mới để test, không phải chốt dáng/giống 100%.** Bắt từ ArmorPlay đã kiểm; không nhập ASH REQUIEM hoặc main.

![Goal, model đã kiểm trước và mái mới](fringe-goal.jpg)

Chỉ uốn bốn cụm tóc có sẵn (hai cụm bạc và hai chỏm đen xuống trán) rồi cho sợi con đi theo. Phần trên nhẹ hơn, đoạn ngọn cong vào tự nhiên hơn. Không dùng ảnh AI thay mesh tóc, không đổi đèn/camera, không thay màu trong bản chốt: thử chỉ đổi lượng pigment cuối cùng không thay đổi đủ tốt để dùng.

| So đúng góc cố định | Trước | Mới |
| --- | ---: | ---: |
| Độ lệch trung bình dải sáng tóc bạc trên 4 hàng đo chính diện | 30.50 px | 22.25 px |
| Sai khác biên đầu nghiêng với Goal | 6.181 px | 5.821 px |
| Vùng mắt nhìn thấy, chính / nghiêng | 973 / 322 px | 973 / 322 px |

Không dùng các số trên làm tỷ lệ giống toàn nhân vật. Ngọn trắng còn khác độ rộng và nếp ở vài góc; cánh giáp vai và huy hiệu vẫn giữ bản ArmorPlay đã test, không đem các thử nghiệm lỗi pose vào. Điều chỉnh tóc, không điều chỉnh áo giáp.

[Goal thật chồng 38%, lưới và clay](fringe-overlay.jpg) · [hai góc đội mũ thật](fringe-helmet.jpg) · [SHA và log chạy lại](fringe-final-proof.json). Hai góc đội mũ 416×416 khớp **từng pixel RGB** trước/sau; Blender mở file bằng 5.0.1 qua MCP, vẫn 0/54 điểm thử lộ da đầu ở sau gáy.

## Chơi thử

Godot 4.8: mở `input/kane/r4/Kane-Godot/project.godot`, F5. Đã import sidecar trên nhánh và giải nén lại ZIP vào thư mục chưa có Godot cache: **2.121 mẫu, 572 lần đổi mũ, 65 xương, 45 clip gốc, 5 morph**. So byte các buffer animation/morph nguyên bản. Không test Windows/FPS thật; không merge.

- Blender SHA256 `d749676f57ab928f7b8c8834d5f790cfd8fe4327e6a15680db9d404677e50179`
- ZIP SHA256 `157a19b3fee3911ab45abe5b40a27252e82b5292705e4a190b2c468b5cd2e967`
- GLB SHA256 `5341a991d116b51e8b796e7c573ccfada72f583f4e86975a139ae37f84e7f815`
