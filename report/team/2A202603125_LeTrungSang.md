# Báo cáo cá nhân · Day 23

- MSSV: `2A202603125`
- Họ và tên: `Lê Trung Sang`
- Tên nhóm: `Ratdenghi` (`K5 - L2`)

## Phần việc và bằng chứng

- **TODO-4 `todo4_dms_ear` (`src/kiem_cabin.py`):** Tính EAR từng mắt bằng `ear_mat` (Bài 3), lấy mức mở của clip = median EAR ở frame `eye=open` của chính clip đó, đặt ngưỡng `45% * median`. Gộp đoạn liên tiếp bằng `runs()` và chỉ cờ khi `eye=open` nhưng EAR < ngưỡng trong đoạn >= 5 frame (`ear_vs_nhan`, mức `tb`, DMS).
- **TODO-5 `todo5_bai3_cau_truc` (`src/kiem_cabin.py`):** Kiểm landmark mặt 50 điểm theo từng `(clip, frame)`: trùng `point_id` (`trung_point_id`), thiếu hẳn skeleton (`thieu_skeleton`), điểm vừa `occluded=1` vừa `outside=1` (`occ_va_out`), đảo trái/phải theo ảnh bằng trung bình x của `mattrai`/`matphai` và `longmaytrai`/`longmayphai` (`dao_trai_phai`). Gộp frame liền nhau bằng `gop_frame()`.
- **`ket-qua/prompt_ai.md`:** Viết quy tắc nhờ AI (quét biển số trong `manifest.csv`, `danh_tinh_bien_so`, Ô 2+), có prompt, code rút gọn, 5 ca SAI/5 ca ĐÚNG và kết quả thử; ghi chỗ sửa regex ranh giới `\b` (bỏ lọt tên file có `_` dính biển số) thành `(?<![A-Za-z0-9])...(?![A-Za-z0-9])`.
- **Kiểm trên dữ liệu:**
  - `lo/CAB-B01` (`ket-qua/report_CAB-B01.csv`): 68 cờ TODO-4/5 (`ear_vs_nhan` 3, `dao_trai_phai` 62, `trung_point_id` 1, `thieu_skeleton` 1, `occ_va_out` 1).
  - `luyen/CAB-L01` (chạy `kiem_cabin.py` + `cham_report.py`): khớp đáp án bắt buộc `dao_trai_phai` 1/1, `occ_va_out` 1/1, `trung_point_id` 1/1; không phát sinh cờ nhầm từ TODO-4/5.

## Điều rút ra

Cờ `ear_vs_nhan` là câu hỏi cần kiểm tay, không phải kết luận nhãn sai: EAR thấp khi `eye=open` có thể do landmark mắt đặt sai (lóa kính/che khuất) chứ không hẳn người nhắm mắt. Cách xác nhận là mở clip/frame bằng `src/xem.py` (hoặc video) để đối chiếu nhãn `eye` với điểm mắt thực tế trước khi sửa. Rủi ro bỏ lọt: frame thiếu điểm mắt khiến `ear_mat` trả `None` nên bị bỏ qua; các đoạn mở mắt nhưng landmark lệch nhẹ (chưa dưới 45% median mở của clip) cũng không bị cờ.