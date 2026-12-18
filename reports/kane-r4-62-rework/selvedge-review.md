# Kane R4 · Selvedge — nếp len may thấp ở mép, nâng cao ở gáy

Goal gốc có cổ khăn quấn cao, phần gáy xếp thành những nếp riêng. Bản trước để lộ cổ và cho khăn tụt thấp. Bản này tạo **một nếp len thật, nối lại với mép khăn gốc** và bo mép trên theo mặt nghiêng/sau. Đèn, camera, tóc/mặt/giáp không đổi. Không sửa phần khăn cũ hoặc đụng các động tác.

![Ba góc Goal và Blender trước/sau](selvedge-collar-goal.jpg)

Cùng khung 512px ở vùng khăn: độ phủ phần nếp trên tăng **.362 → .451** chính diện, **.194 → .391** nghiêng, **.389 → .626** sau. Điểm cao nhất lên từ hàng 82 tới 72/69/69; Goal là 61/63/59. Còn hơi nhọn khi nhìn nghiêng và chưa đến đúng độ cao của tranh. Đó là số đo vùng khăn, **không phải % giống cả nhân vật**. Bản Sewn vuông hơn có độ phủ nhỉnh hơn, nhưng một nếp ngang trơn nhìn như cổ áo đứng; chọn bo Selvedge vì về sau đọc rõ hai lớp vải.

Nếp mới dùng đúng hai xương gốc và cùng chất liệu Oxblood. **Đội Vesper thì nếp thêm tự ẩn, khăn gốc vẫn nguyên**; đây là thay đổi phần hiển thị riêng trong Asset Lab, không đổi hệ trang bị hay động tác.

| Kiểm | Kết quả |
| --- | --- |
| Mesh Blender 5.0.1, đội/tháo mũ | 468 mẫu: 234 không thấy cặp giao mới với mặt, tóc, vai hay giáp; 234 nếp mới ẩn đúng khi đội mũ. Mối ghim hai đầu trùng 0 mm, các mối dọc đáy lệch tối đa 0,45 mm sau skinning theo chứng cứ gốc. |
| Godot 4.8, Lab sidecar, GLB riêng và ZIP giải nén sạch | Mỗi bản 468 bước kiểm nếp/mũ, bộ hồi quy gốc 2.121 mẫu pose + 572 lần đổi mũ; 65 xương/45 clip/5 morph giữ nguyên. 80 đỉnh ánh mắt cũ giữ nguyên. |
| Chi phí bổ sung | 2.208 tam giác, một mesh phụ, +74.348 byte nhị phân, dùng chung texture/chất liệu. Không suy diễn FPS. |
| Chưa chạy | Windows native, GPU/FPS, framebuffer Godot có màn hình, tích hợp game chính. Ảnh là khung Blender thật. Ảnh Goal được đặt trực tiếp trong camera Blender, không dán lên mô hình. |

[Bằng chứng/đối chiếu](selvedge-evidence.json) · [Gắn lại nếp vào file Blender](.scripts/native_sewn_collar.py) · [Đưa đúng nếp vào GLB](.scripts/runtime_cloth_fold_splice.py) · [Godot kiểm mesh và mũ](.scripts/sewn_fold_godot_probe.gd).

Bản thử Asset Lab; không merge main, không khóa tạo hình. Giữ [OrbitalPearl](orbital-pearl-review.md), [JawPinned](jaw-pinned-review.md), [LipContour](lip-review.md) và [RimSoft](rim-review.md).
