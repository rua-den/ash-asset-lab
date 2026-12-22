# Kane / Ember & Rime: nghiên cứu nhịp chuyển động (Lab)

**Phạm vi:** thử nghiệm trình diễn trên đúng bản đã sửa chỗ tay nắm `7a5ef3e`. Chỉ đổi nhịp 3 và 4 của chuỗi 5 nhịp. Không thay mesh, hoạt ảnh nguồn, hai điểm nắm, camera, gameplay hay ba nhịp còn lại.

## Học gì, áp gì

* [Riot Games: Character Animation](https://www.riotgames.com/en/artedu/character-animation) dạy đọc tư thế trước khi tinh chỉnh thời gian và khoảng cách giữa các hình. Áp vào J3 và J4: chốt một tư thế có khoảng trống giữa tay và thân, rồi xem ở cả camera trước và camera chéo. Không lấy tài sản hoặc tư thế mẫu từ Riot.
* [Jonathan Cooper: The 12 Principles of Animation (In Video Games)](https://www.gameanim.com/2019/05/15/the-12-principles-of-animation-in-video-games/) giải thích cách ứng dụng anticipation và follow-through khi nhân vật còn phải phản hồi điều khiển. Áp vào vai, hông và tay: không để tất cả bộ phận tới đích cùng lúc. Giảm quãng dịch chuyển mỗi hình lúc chuẩn bị, không làm chậm cả chuỗi để giả cảm giác có sức nặng.
* [Eric Williams: Combat Canceled](https://www.gamedeveloper.com/game-platforms/combat-canceled-i-god-of-war-i-action-game-design) phân biệt cửa sổ chuyển hành động và phản hồi ngay với nút bấm. Không mang cửa sổ/bộ đệm nào của game khác vào Lab; không thêm hitstop khi không có tiếp xúc được gameplay xác nhận. Trước khi đưa vào game phải thử riêng bằng input thật.

## Đổi cụ thể

| Nhịp | Thay đổi so với bản sửa grip | Bằng chứng ở đúng frame đánh dấu |
|---|---|---|
| J3 (mốc 50) | Giãn dáng chuẩn bị ở cao để đầu kiếm tách khỏi thân, chuyển nhanh qua điểm nhấn, hông hạ rồi thân theo sau. | Chiều dài lưỡi hiện trên màn hình / chiều dài 3D tương ứng: trước 0.51→0.88; chéo 0.79→0.91. |
| J4 (mốc 66) | Chuẩn bị ở thấp, nhịp hồi đi lên; không lặp lại đường chuyển của J3. | Trước 0.68→0.96; chéo 0.14→0.42. Vẫn bị rút ngắn ở camera chéo. |

Các mốc 17/33/50/66/86 ở 30 fps và tổng 3.70 giây giữ nguyên. Đoạn 39–75 có hình khác; ngoài đoạn đó đường chuyển mẫu không đổi. Nhịp nhấn nhanh hơn **cục bộ**, không phải bản quay chậm toàn bộ. Tỉ số chiếu trên không đo mức độ giống Goal, khuất hình, hay cảm giác chơi.

## Quy trình tái sử dụng

1. Chốt một góc gameplay và một góc kiểm tra; giữ camera và điểm nắm cố định trong cặp so sánh. Ghi độ dài nhịp và frame sự kiện gốc.
2. Block các tư thế chuẩn bị → điểm nhấn → hồi. Kiểm tra đường nét ở kích thước chơi thật trước khi thêm chuyển động phụ; một nhịp cần khác nhịp liền kề.
3. Giữ mốc sự kiện; uốn khoảng cách giữa hình thay vì kéo tất cả key cùng hệ số. Cho vai, hông, tay tới đích khác lúc nhưng không phá kết nối tay–đạo cụ. Khóa chân trụ; nếu lăn gót, lấy điểm tựa từ **mesh đế giày** chứ không mặc định khớp ngón là mặt đế.
4. Xem bản trước/sau cùng camera ở 1× để chọn nhịp, 0.25× để bắt lỗi. Đo grip ở nhiều tư thế, kiểm tra xuyên vật thể bằng mesh có skin, so sánh hình ngoài phạm vi chỉnh. Script `qa/compare_craft.py` nhận timeline gốc, timeline thử và đường dẫn JSON kết quả; `qa/review-config.example.json` dùng điểm lòng bàn tay theo từng bên.
5. Chỉ sau khi duyệt mỹ thuật mới thử input thật: vào/ra chuỗi, ngắt chiêu, quay trái/phải và xác nhận thời điểm gameplay. Lab này **không** chứng minh cảm giác điều khiển, sát thương, FPS thiết bị hay hitstop.

**QA cục bộ:** 445 mẫu đường chuyển ở 120 Hz; không tìm thấy lưỡi chạm nhau trong các mẫu. Đã kiểm 1.150 đỉnh mesh hai giày ở 77 tư thế cách nhau nửa frame; không thấy đế xuyên mặt sàn trong các mẫu. Ở tư thế chuẩn, hai đế vốn cách mặt sàn khoảng 6–11 mm, nên không gọi là tiếp đất tuyệt đối. Không khẳng định mọi vải/giáp hết giao nhau. Đây là thử nghiệm ở Lab, không phải tích hợp vào game.
