# Mars R5 — thử lại hổ phách · ASH Asset Lab

**94,7/100 so với Goal** (R4: 94,2). Cải thiện nhỏ, chưa đạt 95. Chọn R5 nếu muốn giữ màu hổ phách ổn định hơn; R4 vẫn nguyên. Không khóa design hay đem vào game.

| Hạng mục | Trọng số | R4 | R5 | Quan sát |
|---|---:|---:|---:|---|
| Form | 45% | 94 | 94 | Y nguyên mesh. Chuôi vẫn có eo khớp tay Kagari R34, không thẳng như Goal. |
| Vật liệu/chi tiết | 35% | 94 | 95,5 | Bỏ metallic ở đúng ba sắc hổ phách. Dưới đèn studio cũ và đèn trắng lạnh, mặt sáng chuyển sang màu mật thay vì sọc vàng/trắng có vẻ kim loại; các mặt tối nâu trà vẫn tách được. Hổ phách vẫn thiếu chiều sâu bên trong như Goal. |
| Độ đọc/fit | 20% | 95 | 95 | Trên Kagari R34 frame 7 không đổi tay, dáng hay điểm gắn. Màu ấm hơn, nhưng góc toàn thân cũ vẫn nhìn mặt tím theo trục. |

Điểm chưa làm tròn: 94,725. Tự chấm visual, không phải pixel match.

- **Thử hai vật liệu thật:** kính bán trong có hấp thụ màu không đẹp hơn đủ rõ và có thêm phụ thuộc vào cách engine xử lý truyền sáng. Bản chọn dùng Principled/glTF PBR opaque, không truyền sáng và không phát quang; màu mật–trà đến từ base color + độ bóng trên mesh hiện có. Không chèn thêm layer 2D, đèn hay VFX vào tài sản.
- **Không đổi hình:** bytes geometry của hai GLB, mesh/accessor/node/transform đúng R4; chỉ 3 material Tea, Amber, Saffron khác. Native Blender reopen giữ cùng mesh/skin/parent/world matrix trên R34, đủ 18 link và 130 action; không dịch camera chính. Hai GLB import Godot 4.8: PASS (3 part / 20 mesh instance). Chưa thử runtime shader trên Windows, animation/gameplay hay GPU.
- **Bằng chứng:** Mars-R5-Review.jpg so Goal, R4/R5 chung camera và dưới hai bộ đèn; ảnh toàn thân và cận trên đúng Kagari R34. QA-R5-GLB.json và QA-R5-Fit.json lưu kiểm tra số liệu; Godot-material-import-R5.txt ghi import thật và ba material đã nhập đúng metallic=0, refraction=false.
