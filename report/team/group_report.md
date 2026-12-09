# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Vũ Tuyết Trinh (tổng hợp), cả nhóm Ratdenghi   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Nguồn số liệu: `ket-qua/report_CAB-B01.csv` (120 cờ) sinh bởi `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`
trên bản code cuối của fork (chạy lại cho kết quả trùng khớp từng byte), và `ket-qua/issue_list.csv` (30 dòng).
Kiểm script trên lô luyện CAB-L01: precision bắt buộc 86,7%, recall bắt buộc 100% (26/26).

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 real, 54 synth) · 56 phiếu · 354 dòng chia tập · 110 người | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame · 11 sự kiện · 143 695 điểm landmark | 79 | 76 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 150 seatbelt, 10 child_seat, 7 item) · 1632 điểm pose | 12 | 11 |
| **Tổng** | | **120** | **113** |

Phân bố cờ theo quy tắc:

- **Hồ sơ (29):** `phieu_khong_hop_le` 14, `thieu_phieu` 2, `phieu_sai_nguoi` 1, `synth_trong_test` 3, `ro_ri_nguoi` 1,
  `o_thieu` 3 (mức tb), `danh_tinh_ten` 1, `danh_tinh_gps` 1, và 3 quy tắc nâng cao `danh_tinh_ten_nang_cao`,
  `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so` mỗi loại 1.
- **DMS (79):** `dao_trai_phai` 62, `su_kien_vs_frame` 4, `frame_thieu_su_kien` 3, `ear_vs_nhan` 3 (mức tb), `chong_lan` 1,
  `gia_tri_khong_hop_le` 1, `end_nho_hon_start` 1, `su_kien_qua_ngan` 1, `trung_point_id` 1, `thieu_skeleton` 1, `occ_va_out` 1.
  Cả 62 cờ `dao_trai_phai` nằm trong cùng một đoạn `cab_1002` frame 30–60 (mỗi frame một cờ cho từng cặp skeleton), tức là một vùng lỗi chứ không phải 62 lỗi.
- **OMS (12):** `thieu_mat_na` 3, `mat_na_trung` 1, `mat_na_phu_tay` 1, `trung_ghe` 1, `tre_ghe_lai` 1, `thieu_thuoc_tinh` 1,
  `pose_dao_lr` 1, `pose_occ_out` 1, `thieu_pose` 1, `pose_thieu_scope` 1 (mức tb).

## 2. Người xem gì

- **Đã mở ảnh/video/bảng: 29 issue, phủ 35/120 cờ** (ghi trong `ket-qua/issue_list.csv`, ảnh trong `ket-qua/issue/`).
  Cách chọn mẫu:
  - **OMS: mở toàn bộ 12/12 cờ** (đủ 11 cờ mức cao + 1 cờ tb) bằng `python src/xem.py oms lo/CAB-B01 <image_id>`:
    I-001 – I-008 (Trân), I-P01 – I-P04 (Trinh).
  - **DMS: 9 cờ**, mỗi quy tắc TODO-3 ít nhất một cờ, mở bằng `xem.py dms` / `xem.py ear` tại một frame trong đoạn:
    MAI-001 – MAI-009 (Mai).
  - **Hồ sơ: 8 issue phủ 14 cờ**, đối chiếu trực tiếp bảng `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv` theo khoá dòng:
    I-H01 – I-H08 (Tiến). I-H03 gộp 5 cờ của phiếu C021 bị rút, I-H04 gộp 3 cờ synthetic trong test.
- **Trong số đã mở: 29 lỗi thật, 0 hợp lệ → precision ước lượng = 100%** (29/29) trên mẫu.
  Mẫu này lệch về cờ mức cao và đã mở đủ OMS, nên chỉ đại diện tốt cho OMS. DMS và hồ sơ cần đọc cùng mục 3.
  - Có 3 ca **"cờ đúng nhưng sửa khác chỗ"**:
    - I-007 (`thieu_mat_na`, ảnh 33): ngực bị che nên lỗi gốc là đoán `belt=fastened`. Việc cần làm là sửa `belt=unknown`, không phải thêm mặt nạ.
    - I-008 (`thieu_mat_na`, ảnh 38): lỗi gốc là `seat` gán theo đầu thay vì theo hông.
    - MAI-006 (`frame_thieu_su_kien`, `cab_1002`): sự kiện phone vẫn có, nhưng start/end bị đảo (cùng chỗ với cờ `end_nho_hon_start`).
- **Mẫu kiểm tay ngoài cờ: 1 mục đối chứng** (I-H09: `cab_2019.mp4` ghi chú "GPS tắt khi thu", không có toạ độ), xác nhận hợp lệ, script không cờ đúng.
  Mẫu này quá nhỏ để ước lượng lỗi lọt. Ước lượng gián tiếp: trên lô luyện script đạt recall 100% (26/26) với cùng loại lỗi.
  Vì vậy lỗi lọt chủ yếu sẽ thuộc các loại script không kiểm (mục 3), không phải các loại đã có quy tắc.

## 3. Rủi ro đã biết (nói thật phần còn lọt)

- **Cờ chưa mở tay (85/120):**
  - 62 cờ `dao_trai_phai` (`cab_1002` frame 30–60).
  - 3 cờ `ear_vs_nhan` (`cab_1003` 154–171, `cab_1004` 92–109): đoạn `cab_1004` trùng với MAI-002 nên có khả năng là lỗi thật.
  - `trung_point_id` (`cab_1005` 200–209), `thieu_skeleton` (`cab_1006` 20–80), `occ_va_out` (`cab_1006` 220–230).
  - `end_nho_hon_start` (`cab_1002` dòng 4) và `su_kien_qua_ngan` (`cab_1005` 141–146): chưa mở riêng, nhưng cùng chỗ với MAI-006 và MAI-003 đã xác nhận.
  - Hồ sơ: 4 cờ phiếu C045 (`nguoi_tick=nhan_vien`), 5 cờ phiếu C026 (thiếu ô `rut_lai`), `thieu_phieu` `cab_2275.mp4` (P039),
    2 ô ma trận `khau_trang|dem_ir` (7/10) và `khau_trang|ham` (8/10), 3 cờ danh tính nâng cao.
  - Các cờ hồ sơ trên cùng loại với issue đã xác nhận nên rủi ro cờ nhầm thấp. Phần DMS Bài 3 phải mở video trước khi sửa.
- **Loại lỗi script không thấy được:**
  - Bài 4: pose đúng thứ tự trái/phải nhưng đặt sai chỗ, hoặc gán sang người ghế bên. TODO-7 chỉ so x của vai 6/7 và hông 12/13.
  - Bài 1: box lỏng/chặt, box không khớp pose (ảnh 28, ann=194 box chỉ ôm đầu), person thiếu hẳn box.
    Seat gán theo đầu chỉ bắt được gián tiếp qua mặt nạ dây (I-008).
  - Bài 2: mặt nạ dây tô thiếu (hở một đoạn dây) hoặc tô lệch khỏi dây.
  - DMS: nhãn `head`/`gaze` sai nhưng vẫn thuộc tập giá trị, mốc start/end lệch vài frame (grader nới 3 frame).
    Chưa có quy tắc MAR/số sự kiện theo kịch bản nên ngáp có nhãn sai mà không có sự kiện có thể lọt.
- **Quy tắc còn báo nhầm/trùng nhiều:**
  - `dao_trai_phai` cờ theo từng frame và từng cặp skeleton, nên một vùng lỗi thành 62 dòng. Lô luyện ghép được 1/1 lỗi,
    các dòng còn lại tính là cờ trùng, không làm giảm precision chấm, nhưng làm người kiểm mất thời gian.
    Định sửa: gộp frame liền nhau bằng `gop_frame()` và gộp các cặp skeleton của cùng đoạn thành một cờ.
  - `ear_vs_nhan` để mức tb vì người đeo kính có EAR lúc mở thấp: cần mở video, không sửa nhãn hàng loạt.

## 4. Quyết định lô: Release / Hold / Rework

- **Quyết định: Hold** (cả nhóm 5/5 thành viên thống nhất ngày 09/12/2026). Không giao khách bản hiện tại. Trả **Rework** có chọn lọc cho các nhãn đã xác nhận, xử lý hồ sơ,
  chạy lại script rồi mới xét Release.
- **Lý do (dẫn mã issue):**
  1. **Đồng ý và quyền riêng tư (chặn cứng, không thể Release):**
     - I-H03: phiếu C021 đã rút ngày 01/12/2026 nhưng vẫn còn 5 clip.
     - I-H01: clip real thiếu phiếu.
     - I-H02: phiếu thuộc người khác.
     - I-H07, I-H08: lộ họ tên trong tên file và toạ độ GPS trong ghi chú.
  2. **Chia tập sai làm hỏng đánh giá model:**
     - I-H04: synthetic nằm ở test.
     - I-H05: P002 có clip ở cả train và test.
  3. **Lỗi nhãn đã xác nhận ở cả ba nhóm, nhưng khu trú theo từng annotation hoặc đoạn frame**, sửa được trong lô.
     Đây là lý do chọn Rework có chọn lọc thay vì làm lại cả lô:
     - OMS Bài 1: I-001, I-002, I-003, I-008.
     - OMS Bài 2: I-004, I-005, I-006, I-007.
     - OMS Bài 4: I-P01 – I-P04.
     - DMS: MAI-001 – MAI-009.
  4. **Độ phủ thiếu:** I-H06, ô `khau_trang|nang_gat` có 0/10 clip thật. Cần thu thêm, không sửa được bằng nhãn.
- **Việc phải xong trước khi gửi khách:**
  1. Xoá 5 clip của P021 cùng nhãn và ghi log rút đồng ý (I-H03). Tạm giữ các clip có phiếu thiếu, sai người hoặc không hợp lệ (I-H01, I-H02 và các cờ C026, C045) tới khi có phiếu hợp lệ.
  2. Đổi tên file ẩn danh, xoá toạ độ, biển số và họ tên khỏi `manifest.csv` (I-H07, I-H08 và 3 cờ danh tính nâng cao).
  3. Chuyển syn_0001–0003 ra khỏi test và gom toàn bộ clip của P002 về một tập (I-H04, I-H05).
  4. Sửa nhãn OMS theo I-001 – I-008, I-P01 – I-P04 và nhãn/sự kiện DMS theo MAI-001 – MAI-009.
  5. Mở video xác nhận 85 cờ chưa mở, ưu tiên `cab_1002` frame 30–60 (`dao_trai_phai`) và các cờ Bài 3 của `cab_1003` – `cab_1006`.
  6. Lập kế hoạch thu thêm clip thật cho ô `khau_trang|nang_gat` (0/10), `khau_trang|dem_ir` (7/10), `khau_trang|ham` (8/10).
  7. Chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`. Chỉ Release khi không còn cờ mức cao chưa xử lý.
