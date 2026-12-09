# Báo cáo cá nhân · Day 23

- MSSV: `2A202603077`
- Họ và tên: `Lương Hoàng Bảo Trân`
- Tên nhóm: `Ratdenghi` (`K5 - L2`)

## Phần việc và bằng chứng

### 1. Hoàn thiện `TODO-6` (`todo6_bai2_mat_na`) trong `src/kiem_cabin.py` và unit test (`tests/test_qc.py`)
- Cài đặt 3 quy tắc kiểm tra mặt nạ dây an toàn (`seatbelt`, Bài 2 Day 22) dùng `PIL.ImageDraw.polygon` và `numpy`:
  - `thieu_mat_na`: `person` có `belt=fastened` nhưng trong ảnh không có mặt nạ `seatbelt` `part=diagonal` cùng `seat`.
  - `mat_na_phu_tay`: điểm cổ tay (`point` `10`, `11`) ở trạng thái Visible (`occluded=0`, `outside=0`) rơi vào vùng mask của mặt nạ `diagonal`.
  - `mat_na_trung`: hai mặt nạ `seatbelt` trong cùng ảnh có diện tích giao vượt quá 30% diện tích mặt nạ nhỏ hơn.
- Tự kiểm bằng unit test `OmsTodo6Test` trong `tests/test_qc.py` (gồm ca hợp lệ, ca cổ tay `occluded=1` không báo nhầm, và 3 ca lỗi cố ý): **2/2 test PASS** (toàn bộ `tests/test_qc.py`: **14/14 PASS**).
- Chạy `cham_report.py` trên lô luyện `luyen/CAB-L01`: bắt đủ **2/2 lỗi bắt buộc** của Bài 2 (`that_day_khong_mask` 1/1 ở ảnh 8 `ann=43`, `mask_phu_tay` 1/1 ở ảnh 9 `ann=49;48`); toàn bộ phần bắt buộc đạt **Recall 100.0% (26/26)**, **Precision 86.7%**, **40/40 điểm script**.

### 2. Xác nhận toàn bộ cờ OMS mức cao & tổng hợp `ket-qua/issue_list.csv`
- Chạy `src/xem.py oms lo/CAB-B01 <image_id>` mở trực tiếp toàn bộ **11/11 cờ OMS mức `cao`** (cùng 1 cờ pose mức `tb` của Trinh), lưu ảnh PNG vào `ket-qua/issue/`:
  - **Bài 1 (3 cờ):** `I-001` (ảnh 3, `trung_ghe` `#18` ngồi `S4` bị gán `S5`), `I-002` (ảnh 9, `tre_ghe_lai` `#51`), `I-003` (ảnh 12, `thieu_thuoc_tinh` `#85` thiếu `belt`).
  - **Bài 2 / TODO-6 (5 cờ):** `I-004` (ảnh 17, `#117` thiếu mặt nạ `diagonal` ở `S2`), `I-005` (ảnh 19, `S1` trùng 2 mặt nạ `lap` 92%), `I-006` (ảnh 21, mặt nạ `#146` phủ cổ tay phải điểm 10 của `#145`), `I-007` (ảnh 33, `#219` `S5` ngực bị che khuất hoàn toàn), `I-008` (ảnh 38, `#246` ngồi `S3` nghiêng đầu sang `S4`).
  - **Bài 4 / TODO-7 (4 cờ của Trinh):** `I-P01`..`I-P04` (ảnh 23, 26, 28, 31).
- Điều phối và ghép bằng chứng DMS của Mai (`MAI-001`..`MAI-009` từ `ket-qua/issue_dms_mai.csv`) cùng hồ sơ của Tiến (`I-H01`..`I-H09`, gồm ca đối chứng `hop_le` `cab_2019.mp4`) thành **30 dòng** trong `ket-qua/issue_list.csv`.

## Điều rút ra

1. **Cờ `thieu_mat_na` giúp phát hiện lỗi gốc ở thuộc tính `belt` và `seat`:** Khi mở ảnh xác nhận 3 cờ `thieu_mat_na` trên `CAB-B01`, không phải ca nào cũng sửa bằng cách "vẽ thêm mặt nạ":
   - Ảnh 17 (`#117`) đúng là thiếu mặt nạ `diagonal` dù dây thấy rõ trên ảnh.
   - Ảnh 33 (`#219`, `S5`) thực chất bị khối đen che toàn bộ ngực (vai và hông đều `Occluded`) — người gán nhãn đã đoán mò `belt=fastened` thay vì `belt=unknown`.
   - Ảnh 38 (`#246`) ngồi ở `S3` (hông và dây `#247/#248` đều ở `S3`) nhưng nghiêng đầu sang `S4` nên bị gán nhầm `seat=S4`. Vì vậy, luôn phải mở ảnh PNG bằng `xem.py` trước khi quyết định hướng sửa.
2. **Giới hạn của kiểm tra mặt nạ tự động:** `TODO-6` mới kiểm tra sự tồn tại của mặt nạ `diagonal`, cổ tay `10/11` nằm trong mask và tỷ lệ trùng giữa các mask; chưa kiểm tra trường hợp mặt nạ bị vẽ lệch khỏi vùng ngực/vai hoặc che khuất phần thân không phải cổ tay (ví dụ cẳng tay, vô-lăng).
