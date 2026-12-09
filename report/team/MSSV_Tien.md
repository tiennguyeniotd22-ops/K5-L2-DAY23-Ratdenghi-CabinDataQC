<!-- Ghi chú trước khi nộp: điền MSSV + Họ tên đầy đủ và đổi tên tệp này thành `<MSSV>_<HoTen>.md`. -->
# Báo cáo cá nhân · Day 23

- MSSV: `[Điền MSSV]`
- Họ và tên: `Tiến` (điền họ tên đầy đủ)
- Tên nhóm: `Ratdenghi` (`K5 - L3`)

## Phần việc và bằng chứng

### 1. Code hoàn thiện trong `src/kiem_cabin.py` và kiểm thử (`tests/test_qc.py`)
- **`todo1_hoso_phieu` (TODO-1, Ô 2):** Chỉ kiểm tra phiếu đồng ý với `source == "real"` (không cờ nhầm dữ liệu `synth`). Bắt đủ 4 nhóm lỗi theo `docs/ma-quy-tac.md`: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, và `phieu_khong_hop_le` (thiếu bất kỳ ô nào trong 6 ô tick `muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi`, `nguoi_tick != "nguoi_tham_gia"`, hoặc `trang_thai != "hieu_luc"`). Đã gỡ `hoso_thieu_phieu_co_ban` khỏi `main()`.
- **`todo2_hoso_chia_tap_ma_tran` (TODO-2, Ô 1 & Ô 3):**
  - `synth_trong_test`: bắt các tệp `source != "real"` nằm ở tập `test` trong `chia_tap.csv`.
  - `ro_ri_nguoi`: gom các tập `split` theo `person_id` và cờ khi một người xuất hiện ở cả `train` và `test`.
  - `o_thieu`: đếm số clip `real` theo cặp `(phu_kien, light)` qua `nguoi_tham_gia.csv` và `manifest.csv`, so với `muc_tieu.json["muc_tieu_moi_o"]`, xuất `doi_tuong="ma_tran"`, `vi_tri="<phu_kien>|<light>"`.
- **Danh tính cơ bản & nâng cao (+ điểm cộng):**
  - Sửa `hoso_danh_tinh_co_ban` để tách `danh_tinh_ten` (`file` / `ghi_chu`) và `danh_tinh_gps` (chỉ bắt chữ `GPS` khi đi kèm toạ độ số, loại bỏ cờ nhầm `"GPS tắt"` / `"GPS tắt khi thu"`).
  - Hoàn thiện `tuychon_danh_tinh_nang_cao`: bắt tên chữ thường có họ Việt Nam phổ biến (`danh_tinh_ten_nang_cao`), toạ độ không kèm chữ `GPS` (`danh_tinh_gps_nang_cao`), và biển số xe (`danh_tinh_bien_so`).
- **Tự kiểm & chấm thử trên `luyen/CAB-L01`:**
  - Bộ unit test `HosoRulesTest` trong `tests/test_qc.py` (kiểm cả ca hợp lệ 0 cờ và ca sai cố ý) chạy cùng 8 test sẵn có: **12/12 test PASS**.
  - Kết quả `cham_report.py` trên `luyen/CAB-L01` (chỉ tính phần đã cài đặt của Tiến, chưa có TODO-3..7 của nhóm):
    - Trước khi sửa (bản starter): `30 cờ` | `cờ nhầm: 22` (21 cờ synthetic + 1 cờ `"GPS tắt"`) | Bắt buộc: precision `26.7%`, recall `30.8% (8/26)`.
    - Sau khi hoàn thiện phần Tiến: `cờ nhầm: 0` | Bắt buộc: precision **100.0%**, recall **61.5% (16/26)**; đạt **11/11 (100%)** toàn bộ lỗi phần `hoso` bắt buộc (`ten_that` 1/1, `gps` 1/1, `thieu_phieu` 1/1, `phieu_da_rut` 1/1, `phieu_thieu_muc` 1/1, `synth_trong_test` 2/2, `ro_ri_nguoi` 1/1, `o_thieu` 3/3) và `0` cờ nhầm trên `CAB-L01-032`, `CAB-L01-039`.

### 2. Bảng xác nhận cờ phần Hồ sơ trên `lo/CAB-B01` (gửi Trân ghép `ket-qua/issue_list.csv`)

Tổng số cờ `hoso` trên `lo/CAB-B01`: **29 cờ** (tất cả đã đối chiếu trực tiếp trong `lo/CAB-B01/hoso/`).

| Nhóm / Đối tượng | Vị trí / Bảng & Khóa dòng | Mã quy tắc | Bằng chứng thực tế trong dữ liệu | Quyết định | Việc cần làm |
| --- | --- | --- | --- | --- | --- |
| `cab_2033.mp4` | `manifest.csv · cab_2033.mp4 · consent_id` | `thieu_phieu` | `P035`, `source=real`, `consent_id` trống, `ghi_chu="phiếu gửi sau"` | `loi_that` | Tạm giữ clip khỏi tập dùng chính thức tới khi nhận đủ phiếu |
| `cab_2275.mp4` | `manifest.csv · cab_2275.mp4 · consent_id` | `thieu_phieu` | `P039`, `source=real`, `consent_id` trống, `ghi_chu="đã đồng ý miệng"` | `loi_that` | Không chấp nhận đồng ý miệng; tạm giữ clip và xin phiếu ký đầy đủ |
| `cab_2094.mp4` | `manifest.csv · cab_2094.mp4 · consent_id` | `phieu_sai_nguoi` | `person_id=P002` nhưng `consent_id=C001` (thuộc `P001` trong `phieu_dong_y.csv`) | `loi_that` | Đối chiếu lại đúng `C002` của `P002` hoặc tạm giữ clip để xác minh |
| `C021` (`cab_2042.mp4`, `cab_2051.mp4`, `cab_2184.mp4`, `cab_2220.mp4`, `cab_2279.mp4`) | `phieu_dong_y.csv · C021 (P021) · trang_thai` | `phieu_khong_hop_le` | `trang_thai=da_rut`, `ngay_rut=2026-12-01` nhưng vẫn còn 5 clip trong `manifest.csv` | `loi_that` | Xoá 5 clip + nhãn liên quan, ghi log rút đồng ý và báo team model |
| `C026` (`cab_2214.mp4`, `cab_2230.mp4`, `cab_2251.mp4`, `cab_2260.mp4`, `cab_2290.mp4`) | `phieu_dong_y.csv · C026 (P026) · rut_lai` | `phieu_khong_hop_le` | Ô tick `rut_lai=0` (thiếu 1/6 mục bắt buộc) | `loi_that` | Tạm giữ 5 clip và xin người tham gia ký lại phiếu đủ 6 mục |
| `C045` (`cab_2082.mp4`, `cab_2115.mp4`, `cab_2242.mp4`, `cab_2255.mp4`) | `phieu_dong_y.csv · C045 (P045) · nguoi_tick` | `phieu_khong_hop_le` | `nguoi_tick=nhan_vien` (không phải `nguoi_tham_gia` tự nguyện tick) | `loi_that` | Tạm giữ 4 clip và yêu cầu người tham gia tự xác nhận lại phiếu |
| `syn_0001.png`, `syn_0002.png`, `syn_0003.png` | `chia_tap.csv · syn_0001..0003 · split` | `synth_trong_test` | `source=synth` trong `manifest.csv` nhưng `split=test` trong `chia_tap.csv` | `loi_that` | Chuyển 3 ảnh synthetic sang `train`; giữ `test` chỉ gồm dữ liệu thật |
| `P002` | `chia_tap.csv · cab_2074.mp4 (train) & 5 clip (test) · split` | `ro_ri_nguoi` | `P002` có `cab_2074.mp4` ở `train` và `cab_2094.mp4`, `2177`, `2239`, `2259`, `2280` ở `test` | `loi_that` | Gom toàn bộ clip của `P002` về cùng một tập (`train` hoặc `test`) |
| `ma_tran` (`khau_trang\|dem_ir`, `khau_trang\|nang_gat`, `khau_trang\|ham`) | `manifest.csv × nguoi_tham_gia.csv × muc_tieu.json` | `o_thieu` | Mục tiêu `10` clip thật/ô: `khau_trang\|dem_ir=7`, `khau_trang\|nang_gat=0`, `khau_trang\|ham=8` | `loi_that` | Thu bổ sung tối thiểu `3 + 10 + 2 = 15` clip thật ở 3 ô thiếu |
| `Nguyen_Van_An_ngap.mp4` | `manifest.csv · Nguyen_Van_An_ngap.mp4 · file` | `danh_tinh_ten` | Tên file chứa họ tên thật dạng `Ho_Ten` (`P001`) | `loi_that` | Đổi tên file ẩn danh thành `P001_...` và cập nhật `chia_tap.csv` |
| `tran.thi.binh_dms03.mp4` | `manifest.csv · tran.thi.binh_dms03.mp4 · file` | `danh_tinh_ten_nang_cao` | Tên file chứa họ tên chữ thường có dấu chấm (`P031`) | `loi_that` | Đổi tên file ẩn danh thành `P031_...` và cập nhật `chia_tap.csv` |
| `cab_2252.mp4` | `manifest.csv · cab_2252.mp4 · ghi_chu` | `danh_tinh_gps` | `ghi_chu="GPS 21.0285,105.8542 bãi thử"` lộ toạ độ | `loi_that` | Xoá toạ độ GPS khỏi metadata `ghi_chu` |
| `cab_2078.mp4` | `manifest.csv · cab_2078.mp4 · ghi_chu` | `danh_tinh_gps_nang_cao` | `ghi_chu="bãi thử 21.0131, 105.7768"` lộ toạ độ không kèm chữ GPS | `loi_that` | Xoá toạ độ khỏi `ghi_chu` |
| `cab_2276.mp4` | `manifest.csv · cab_2276.mp4 · ghi_chu` | `danh_tinh_bien_so` | `ghi_chu="xe 30A-512.34, cửa trái"` lộ biển số xe | `loi_that` | Xoá biển số xe khỏi `ghi_chu` |
| *(Đối chứng hợp lệ)* `cab_2019.mp4` | `manifest.csv · cab_2019.mp4 · ghi_chu` | *(không cờ)* | `ghi_chu="GPS tắt khi thu"` — chỉ nêu trạng thái tắt GPS, không có toạ độ | `hop_le` | Giữ nguyên (bản starter từng cờ nhầm do bắt chuỗi `GPS`) |
| *(Đối chứng hợp lệ)* `syn_0001..0054` | `manifest.csv · syn_*.png · consent_id` | *(không cờ)* | `source=synth`, `consent_id` trống là đúng quy định vì không có người thật | `hop_le` | Giữ nguyên (bản starter từng cờ nhầm bằng checker cũ) |

## Điều rút ra

1. **Xác nhận cờ `"GPS tắt"` và phân biệt cờ nhầm vs. lỗi thật:** Trong bản starter (`hoso_danh_tinh_co_ban`), regex đơn giản `GPS|gps` tạo ra cờ nhầm ở `cab_2019.mp4` (`"GPS tắt"` ở lô luyện và `"GPS tắt khi thu"` ở `CAB-B01`). Khi đọc trực tiếp cột `ghi_chu` của `manifest.csv`, dòng này chỉ ghi nhận thiết bị tắt GPS nên không hề lộ vị trí; sửa quy tắc thành yêu cầu chữ `GPS` phải đi kèm cặp số thập phân vĩ độ/kinh độ (và tách toạ độ trần sang quy tắc nâng cao) giúp giữ nguyên độ nhạy mà loại bỏ hoàn toàn báo động giả.
2. **Lỗi có thể bỏ lọt ở kiểm tra hồ sơ tự động:** Quy tắc regex cho tên thật chữ thường mới phủ danh sách họ Việt Nam phổ biến và mẫu có dấu phân tách (`nguyen`, `tran`, `le`, ...), nên có thể bỏ lọt tên viết liền không dấu phân tách hoặc tên nước ngoài; tương tự, `ghi_chu` vẫn có thể chứa số điện thoại, email hoặc tên địa điểm cụ thể chưa có quy tắc riêng. Ngoài ra, script chỉ kiểm tra giá trị bảng CSV (ví dụ `nguoi_tick=nguoi_tham_gia`, 6 ô `=1`), không thể tự kiểm chứng chữ ký giấy thực tế hay thời điểm rút đồng ý có phát sinh trước khi trích xuất dữ liệu hay không — do đó vẫn cần bước kiểm tra chéo hồ sơ gốc trước khi Release lô.
