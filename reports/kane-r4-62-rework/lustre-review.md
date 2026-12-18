# Kane R4 • Màu lớp tóc dưới gáy

Ở góc sau, phần tóc sát gáy bị thành một mảng đen phẳng. Thử nắn mesh trước nhưng lộ một điểm da đầu; sau khi che lại thì phần tối vẫn không đẹp hơn, nên **giữ nguyên toàn bộ mesh EyeHood**. Dùng lớp màu cục bộ trên chính vỏ tóc có sẵn. Giữ nguyên đèn, camera, bảng màu giáp, 65 xương và 45 clip. Không chiếu ảnh lên model thay tóc.

![Goal thật và hai phương án màu dưới tóc](lustre-compare.jpg)

Chọn **NapeLustreSoft**: ở patch trung tâm 4.303 pixel đúng góc sau, median Goal [27,23,26], EyeHood [19,14,17], bản mới [27,22,25]. Khoảng cách median RGB **15.03→1.41**, trung bình bốn patch **13.48→4.91**. Phương án đậm hơn tiệp nếp sâu nhất nhưng làm vùng kế bên sáng quá. Góc chính diện không có pixel nào đổi quá 1 đơn vị RGB. Góc 225° là hình chụp model thật để soi, không có ảnh Goal gốc riêng. Lọn tóc dưới vẫn dày hơn tranh, chưa chốt art.

[Goal thật chồng vào camera 38%](lustre-raw/registered/wire.png) · [Clay tắt vật liệu](lustre-raw/registered/clay.png) · [bản màu sạch](lustre-raw/registered/clean.png) · [QA và mã kiểm](lustre-proof.json).

Bản F5 chỉ thay dữ liệu ảnh **KaneHair** trong GLB (đã kiểm byte mọi thuộc tính mesh, ảnh da, material, xương và animation). Godot 4.8 Linux sidecar/portable/fresh đều chạy: **65 xương, 45 động tác, 5 morph, 2.121 mẫu, 572 lần đổi mũ**. Hai ảnh đội mũ 416×416 khớp từng pixel RGB. Không phải benchmark FPS hay test Windows; không merge main và không nhập game ASH REQUIEM.

- Blender SHA-256 `2573b04757e311d1b254fa2867484759d27ab45f6e8e5be10b280d781ff17ea7`
- ZIP SHA-256 `a8a37fac1a3c0fe4fb08db618894a6d6b4a37899d00bc8e624bcfa80a587d977`
- GLB SHA-256 `fc25724c0a7c2e5da4b139acb8185c7ec1e44eb78536463a3b686e9030c385cc`

## Trọn sáu hình Goal và tám góc đầu của đúng bản F5 này

[3 Goal đầu: ảnh gốc, wire 38%, clay, sạch](lustre-canonical-head.jpg) · [3 Goal thân: ảnh gốc, wire 38%, clay, sạch](lustre-canonical-body.jpg) · [quay 8 góc đầu](lustre-8-head.jpg) · [SHA của 26 frame Blender thật](lustre-26-frame-shas.json). Cùng đúng native `2573b047…` từ commit vật liệu, không lấy hình body cũ để thay. Set 8 góc quay là model thật nhìn từ nhiều góc, không phải 8 ảnh Goal chính thức. Commit này chỉ thêm chứng cứ, không đổi model hoặc F5.
