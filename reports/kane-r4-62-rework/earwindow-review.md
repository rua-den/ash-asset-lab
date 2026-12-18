# Kane R4 • Mở vành tai ở góc nghiêng

Ảnh Goal có vành tai thấy rõ. Bản đang giao đã đặt mesh tai gần đúng, nhưng ba lọn tóc đè phần trên. Bản **EarWindowSoft** giữ nguyên tai và mặt thật, cuộn nhẹ ba lọn và sợi con theo camera nghiêng gốc để vành tai thoáng hơn. Bản mạnh hơn cho vùng tóc ngang tai gắt hơn và không thấy thêm tai, nên loại.

![So thật ba góc: Goal, trước, mở nhẹ, mở mạnh](earwindow-goal.jpg)

Trong vùng tai thật cùng nằm trong đường nét tai ảnh Goal, thấy **2,361 / 3,765 → 3,083 / 3,765 px** (62.7% → 81.9%). Bản mạnh chỉ 3,076 px. Đây là vùng vành tai đo, không phải phần trăm giống mặt. Gốc vành tai và thái dương còn khác nét vẽ ở độ mềm đường luồn tóc; không thay hình tai để đánh lừa phép đo.

[Goal 38% chồng khung và clay](earwindow-overlay.jpg) · [ảnh thật, biểu mẫu kiểm và mã file](earwindow-proof.json). Scalp 0/54 mẫu lộ da đầu; không có polygon giao mới giữa phần tóc đổi và khăn/giáp ở **234 khung kiểm** của clip gốc. Hai ảnh Blender đội mũ 416×416 trùng từng pixel RGB với bản màu gáy.

Godot 4.8 F5 từ folder giải nén sạch: 65 xương, 45 động tác, 5 morph, 2.121 mẫu, 572 lần đội/tháo mũ. Byte position/normal đổi đúng ba thành phần tóc; ảnh tóc bake lại, mặt/skin/PBR/giáp giữ nguyên. 17.550 buffer animation và cùng boot gốc. Không test Windows hay GPU/FPS. Lab riêng, chưa nhập game hoặc merge main.

- Blender SHA-256 `d1a73f3eb707a2f41c9483933e9ee2ba1d82d0bc230a9511fd55f51bfd4f7aa4`
- ZIP SHA-256 `f72e72e9f40464b7898025209b3129dda988ca9728942ee599e76bec1b3b725a`
- GLB SHA-256 `f7502f6575f92a69df4312518d90603f2a4b33b9df9f96cca119cfc93c16a680`
