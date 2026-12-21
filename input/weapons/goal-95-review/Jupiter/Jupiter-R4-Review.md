# Jupiter R4 · Champagne Sable · Kagari R34

**Nhận định của người dựng: 95,3/100 (≈95%).** Đây là điểm thị giác theo rubric Lab, không phải 95% pixel trùng, chưa phải phê duyệt owner hay tích hợp game.

| Tiêu chí | R3 | R4 | Bằng chứng / giới hạn |
|---|---:|---:|---|
| Dáng, đường viền, tỷ lệ (45%) | 87 | 96 | Đầu trên và dưới nay có độ bất đối xứng đúng theo bức vẽ. Đỉnh 6 liềm, hai mũ vàng, hai đầu cong và viên tím đã đăng ký theo Goal. Điểm trừ: eo đỏ giữa vẫn thanh hơn bản minh họa để giữ thế nắm; vùng gốc liềm có độ cong 3D. |
| Vật liệu và chi tiết (35%) | 82 | 94 | Mặt xanh đen, đường champagne, nếp bạc sáng/tối riêng; amethyst ở giữa, vân đỏ chéo sơn vào UV gói trong GLB. Sai khác còn thấy khi soi: vùng bắt sáng của bạc và sắc kim loại phụ thuộc ánh sáng thật, viền vàng ở mũ trông góc cạnh hơn nét vẽ. |
| Đọc hình và độ vừa ở tư thế R34 (20%) | 86 | 96 | Đọc thành ba lớp đen–bạc–ruby ở toàn thân; khung 3/4 không còn nét trắng tách khỏi nút. Socket và bàn tay giữ nguyên, viên tím bị các ngón che một phần như đồ đang cầm; chưa chứng minh cho pose khác. |

0,45×96 + 0,35×94 + 0,20×96 = 95,30. Khác đáng kể nhất với minh họa: độ dày cán đúng nơi Kagari ôm, hình khối nhẵn của bạc so với nét cọ, chất liệu trên mẫu 3D thay đổi theo ánh sáng.

## Thay đổi và những bản thử không dùng
- Từ đúng Jupiter R3 trên Lab main; dùng **Blender 4.3.2 thực qua stdio MCP**, xuất GLB và render Cycles CPU. Không vẽ đè trên ảnh, không dùng ảnh AI hoặc VFX để bù chi tiết.
- Đặt mốc thủ công trên góc thẳng của [Goal gốc](https://github.com/rua-den/ash-asset-lab/blob/e50cf07854e262149bf144ffd4d255b4b8e30afe/docs/art/weapons/goals/Lunar-Bow-R2-Goal.png), chỉnh mặt ngoài & góc cạnh. Vòng đầu lệch hai đầu của nét trắng, đã bỏ. Một vòng khác dùng 4 mặt bạc chồng bị ló mép ở liềm dưới, đã bỏ; bản cuối nếp gấp nằm ngay trong hình học liềm.
- 11 mốc hình học trên mặt thẳng: sai lệch trung bình với điểm vẽ đã chọn **R3 16,02 px → R4 0,85 px**, R4 tối đa 1,89 px trên bản tham chiếu 1150×767. Cả hai mô hình dùng chung một phép chiếu; chính các mốc này có dùng để chỉnh hình. **Không dùng số này làm điểm độc lập hay độ trùng toàn ảnh.** Không nói gì về vật liệu, khớp chiều sâu hoặc gameplay.
- Board so sánh Goal/R3/R4 dùng cùng camera Blender, ánh sáng, tỷ lệ cho **R3 & R4**, thêm góc cạnh, 3/4 và cận vùng tay, liềm trên & dưới. Hình Goal là crop blueprint gốc chứ không phải render Blender.

## Kiểm tra kỹ thuật
- Jupiter-R4.glb: Godot 4.8.0 stable 6b1d9928d **PASS** (headless GLTFDocument, 32 MeshInstance3D, 6592 tris, 0 emissive, 0 rig trong prop). Texture ruby PNG và tọa độ UV nằm trong GLB, không có đường dẫn texture rời. Đây là kiểm tra import, không phải test FPS hoặc ảnh framebuffer Godot.
- Dựng và mở lại độc lập hai file R3/R4 fitted: **65 xương, 22 mesh nhân vật có skin, rest/pose, transform gắn hand_l và dữ liệu nhân vật không thay đổi**. Kết quả hash trong R34-proof.json. Bàn tay/các ngón không được vẽ hoặc đổi pose. Hai neo của nét trắng được đối chiếu thêm trong mesh và render thẳng/3⁄4.
- **NOT_RUN**: hoạt ảnh chuyển pose, clipping toàn chuyển động, gameplay, GPU/FPS, cầm sang nhân vật khác. Phạm vi chỉ là Lab.
