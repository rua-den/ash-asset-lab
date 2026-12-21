# JUPITER R3 · Kagari R34
**85% sát Goal theo đánh giá thị giác**, không phải số đo pixel, số QA hay kết quả gameplay.

| Tiêu chí | Trọng số | Điểm |
|---|---:|---:|
| Dáng tổng thể và đường viền | 45% | 87/100 |
| Chất liệu và chi tiết nhìn thấy | 35% | 82/100 |
| Dễ nhận ra và dáng cầm trên Kagari | 20% | 86/100 |

0,45×87 + 0,35×82 + 0,20×86 = 85,05, làm tròn thành 85%. Cùng rubric cho các mẫu Lab. Đặt ảnh Blender R3 góc thẳng/góc cạnh cạnh bản vẽ Goal; kiểm tra điểm nhận diện ở khung toàn thân và cận bàn tay Kagari R34. Không suy ra độ vừa tay ở pose khác hoặc đọc hình ở khoảng cách chơi thực tế.

- Dáng chính đã có nhịp cong, mỗi nửa hai liềm hướng ra và một liềm nhỏ hướng vào; đường gấp bạc vẫn khác góc/độ rõ trên Goal.
- Bạc, nền tối, viền đồng và cán màu rượu đủ tách bạch. Cán R3 mảnh hơn Goal để giữ bàn tay Kagari ôm đúng; viên tím nằm cao hơn, vòng đồng ở cạnh cán tròn hơn bản vẽ.
- Giữ đúng điểm gắn tay trái và ngón khép ở pose tĩnh; chưa kiểm tra hoạt ảnh, clipping qua mọi pose, gameplay hay hiệu năng.

**Phạm vi.** Chỉ đổi tên JUPITER và nhãn node Blender/GLB. Không đổi mesh, vật liệu, pose, transform, rig, socket hand_l, animation hay thành phần gameplay. Hình là render Blender Cycles thực tế của đúng hình học R3; không dùng ảnh sinh giả thay render. GLB kiểm tra BIN chunk nguyên vẹn, JSON chỉ đổi 7 tên node. File Blender kiểm tra hash hình học và local/world matrices trước/sau. Chưa push hay merge vào Lab/game.

**Provenance.** Goal gốc: [Lunar-Bow-R2-Goal.png, ash-asset-lab e50cf07](https://github.com/rua-den/ash-asset-lab/blob/e50cf07854e262149bf144ffd4d255b4b8e30afe/docs/art/weapons/goals/Lunar-Bow-R2-Goal.png). Đầu vào relabel: R3 native Blender, GLB và R34 fitted Blender proof cùng hình học đã giao duyệt.
