# Báo cáo cá nhân · Day 23

- MSSV: 2A202603164
- Họ và tên: Vũ Tuyết Trinh
- Tên nhóm: Ratdenghi

## Phần việc và bằng chứng

**1. TODO-7 · Bài 4 pose 17 điểm** (`src/kiem_cabin.py`, hàm `todo7_bai4_pose`, commit `7f2c46c`).
Bốn quy tắc theo guideline Day 22 và bảng mã QC:

| Mã | Điều kiện cờ |
|---|---|
| `thieu_pose` | person không có điểm pose nào |
| `pose_occ_out` | điểm vừa `occluded=1` vừa `outside=1` |
| `pose_thieu_scope` | dưới 6 điểm Visible, còn mốc đầu 1–5, không ghi `UNCERTAIN_SCOPE` |
| `pose_dao_lr` | `x(7) >= x(6)` hoặc `x(13) >= x(12)` theo ảnh; **không** kiểm cổ tay vì khoanh tay hợp lệ |

**2. Tự kiểm 10 ca (5 sai, 5 đúng), cả 10 ra đúng kỳ vọng:**

| Ca | Kết quả script |
|---|---|
| Sai 1: không có pose | `thieu_pose` |
| Sai 2: điểm 14 occluded + outside | `pose_occ_out` |
| Sai 3: 5/17 Visible, còn mốc đầu, không scope | `pose_thieu_scope` |
| Sai 4: đảo vai 6/7 | `pose_dao_lr` |
| Sai 5: đảo hông 12/13 | `pose_dao_lr` |
| Đúng 1: pose đủ, L bên trái ảnh | không cờ |
| Đúng 2: khoanh tay (cổ tay 10/11 bắt chéo) | không cờ |
| Đúng 3: 5/17 Visible nhưng đã ghi `UNCERTAIN_SCOPE` | không cờ |
| Đúng 4: ít điểm, không còn mốc đầu (quay lưng) | không cờ |
| Đúng 5: vai 7 Outside, không có x | không cờ (bỏ qua so L/R) |

Trên lô luyện CAB-L01: bắt 2/2 lỗi pose của đáp án (`pose_dao_lr` ảnh 10, `pose_thieu_scope` ảnh 12),
không cờ ca khoanh tay hợp lệ ở ảnh 11.

**3. Xác nhận 4 cờ pose trên CAB-B01** bằng `python src/xem.py oms lo/CAB-B01 <image_id>`,
ảnh lưu ở `ket-qua/issue/`, dòng issue ở `ket-qua/issue_pose_trinh.csv`. Cả 4 là lỗi thật:

| Issue | Ảnh / ann | Kết luận |
|---|---|---|
| I-P01 | 23 / ann=160 (S2) | đảo L/R cả vai và hông → đổi lại số điểm theo ảnh |
| I-P02 | 26 / ann=180 (S3) | gối 14 nằm trong khung, bị ghế S1 che → sửa `outside=0`, giữ `occluded=1` |
| I-P03 | 28 / ann=194 (S4) | chỉ 5/17 điểm Visible → ghi `UNCERTAIN_SCOPE` |
| I-P04 | 31 / ann=206 (S3) | người thấy rõ nhưng không có pose → gán bổ sung 17 điểm |

**4. Tổng hợp Ô 4** trong `report/team/group_report.md` và chuẩn bị lý do quyết định lô.

## Điều rút ra

Cờ I-P02 (`pose_occ_out`) cho thấy một cờ cần mở ảnh mới biết sửa ở đâu: script chỉ báo "mâu thuẫn",
còn ảnh mới cho biết gối 14 nằm trong khung và bị lưng ghế S1 che, nên giữ `occluded=1` và bỏ `outside`, không phải ngược lại.

Lỗi có thể lọt: quy tắc `pose_dao_lr` chỉ so vai và hông. Nếu người gán đặt đúng thứ tự trái/phải nhưng đặt
sai chỗ (ví dụ điểm vai rơi vào cổ, hoặc pose gán nhầm sang người ghế bên) thì script không thấy. Ở ảnh 28,
box ann=194 chỉ ôm phần đầu dù pose có điểm thân bị che; script không kiểm độ khớp box ↔ pose.
Cách xử lý: kiểm thêm điểm vai/hông nằm trong box person và trung điểm hông nằm trong vùng ghế đúng `seat`
(`so_do_ghe.json`), là quy tắc nâng cao `seat_theo_hong`.
