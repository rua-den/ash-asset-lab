# Kane R4 • Nắn tóc bên và gáy

Bản thử **SideWave**, chưa phải chốt kiểu tóc. Từ FringeHybrid đã kiểm, nắn thật bảy cụm tóc và đuôi sợi có sẵn bên/gáy. **Không** đổi tóc bạc trước trán, mắt, mặt, giáp, đèn, hay camera. Giữ R4/rig gốc. Xem riêng các góc chưa có ảnh chủ sở hữu, không lấy ảnh suy ra làm Goal.

![Goal, bản trước và model sau](sidewave-goal.jpg)

**Điều chỉnh nhìn thấy:** thu nhóm sợi vểnh trên đỉnh sau, bù phần thiếu thể tích ở giữa vòm sau, thu chuyển tiếp phía trên gáy trong khi giữ phần đuôi gần Goal hơn. Nét tóc còn đọc như bó dày ở sau, khác độ nhuyễn trong tranh. Thử SideFlow nhẹ hơn làm vùng chuyển tiếp thừa 1 px; SideWave giữ vùng đó gần mức cũ. Không đổi màu da, mắt hay tạo thêm đối tượng tóc.

| Khoanh biên đúng camera profile 512px | Sai lệch trước → sau |
| --- | ---: |
| Đỉnh sau, y18–34 | 32.71 → 17.23 px |
| Giữa vòm sau, y72–230 | 4.82 → 2.38 px |
| Chuyển tiếp, y297–317 | 8.76 → 8.81 px |
| Đuôi gáy, y325–354 | 6.53 → 2.93 px |
| Đường biên đầu nghiêng, hai chiều | 5.821 → 5.570 px |
| Mặt chính, hai chiều | 4.143 → 4.143 px |

Các số trên là sai lệch cục bộ theo pixel, không phải % giống toàn model. Tái kiểm 0/54 điểm thử thấy da đầu, hai ảnh đội mũ trùng từng pixel RGB. So 234 mốc rig Blender trên mesh xuất Godot (không subdivision riêng của Blender), không có thêm cặp hoặc tăng số giao của polygon tóc đã nắn với khăn/giáp vai/giáp ngực; không suy ra toàn bộ thời gian giữa các mốc.

[Goal chồng thật 38%, lưới, clay và model sạch](sidewave-overlay.jpg) · [log và SHA kiểm lại](sidewave-proof.json). Bốn dòng là chính, nghiêng, 3/4 gần đúng, và crop từ **Body-Back gốc** cho gáy. Hình model là Cycles render thật qua Blender 5.0.1 MCP; không phải hình AI hay Godot screenshot.

### Test ngay

Mở `input/kane/r4/Kane-Godot/project.godot` với Godot 4.8 → F5. Bản sidecar và gói ZIP đã thử, trong đó ZIP được giải nén trong thư mục chưa có cache và chạy lại: **2.121 mẫu, 572 lần đổi mũ, 65 xương, 45 clip, 5 morph**. Ba cụm hair position/normal và atlas tóc đổi; texture mặt vẫn cùng byte. Các buffer animation, weights, index và morph không đổi. Windows/GPU FPS không chạy. Lab branch riêng, không merge main/can thiệp game.

- Blender SHA-256 `80f9fdff6423f18fde0cdbeff8e96c9398f831ef6020173c53661c69569790d9`
- ZIP SHA-256 `d8db1a023a7f4d468bf01ebaee6abdaabb16ab66f0a6fbbcb2af899bccf42aa3`
- GLB SHA-256 `5888dc9fc2db0c466a6f4cd7be9d4848cc5f094a5fc47a5f06a29d9d236e34a8`

## Quay đầu 8 góc trên cùng SideWave

[8 ảnh Blender thật](sidewave-orbit.jpg) · [hồ sơ SHA của 8 frame](sidewave-orbit.json) · [ảnh gốc từng góc](sidewave-raw/orbit). Đây là vòng nhìn cùng mesh đã kiểm F5, không phải tám ảnh Goal chính thức. Góc 225° còn bè và tối ở cụm tóc dưới sau tai; ảnh Goal gốc chỉ có toàn thân mặt sau, không tự coi góc chéo đó là một Goal mới. Commit này chỉ thêm ảnh, không đổi model, đèn trong file giao, runtime, hoặc rig.
