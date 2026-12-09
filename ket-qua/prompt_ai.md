# Nhờ trợ lý AI viết một quy tắc kiểm — biển số trong manifest (Day 23)

1. **Dữ liệu vào**: `lo/CAB-B01/hoso/manifest.csv`, cột `file` (tên file) và `ghi_chu` (text). Dữ liệu đã giả danh hoá; không có ảnh/video.
2. **Quy tắc** — chép từ guideline Ô 2 (danh tính/PII): cờ dòng có biển số xe trong tên file hoặc ghi chú (vd `30A-512.34`, `51H-12345`). Không cờ "GPS tắt" hay mã không phải biển số.
3. **Kết quả ra**: thêm dòng vào `ket-qua/report_CAB-B01.csv` với cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet` (phan=`hoso`, doi_tuong=tên file, vi_tri=`file`/`ghi_chu`, quy_tac=`danh_tinh_bien_so`, muc=`cao`, bai=`Ô 2+`).
4. **Ràng buộc**: chỉ thư viện chuẩn (`re`, `csv`); dưới 15 dòng mỗi quy tắc; không đọc ảnh/video.

**Không dán ảnh mặt hay video vào trợ lý AI.**

## Prompt đã dùng
> Viết hàm Python (stdlib only, <15 dòng) quét `manifest.csv` (cột `file`, `ghi_chu`), cờ dòng chứa biển số VN dạng `30A-512.34` hoặc `51H-12345` bằng regex. Trả về record (file, vi_tri, gia_tri). Không đọc ảnh/video, không dùng thư viện ngoài.

## Thử trước khi tin (nộp kèm)
Code AI viết (rút gọn, giống `tuychon_danh_tinh_nang_cao` trong `src/kiem_cabin.py`):
```python
import re
bt_bien_so = re.compile(r"\b\d{2}[A-Z]\d?-\d{3,5}(?:\.\d{2})?\b")
# cờ nếu bt_bien_so.search(r["ghi_chu"]) hoặc search(r["file"])
```

| Bộ | Ca (file \| ghi_chu) | Mong đợi | Kết quả |
|---|---|---:|---|
| SAI 1 | `cab_3001.mp4` \| `bien so 30A-512.34` | 1 cờ | FLAG |
| SAI 2 | `cab_3002.mp4` \| `xe 51H-12345 ra cong` | 1 cờ | FLAG |
| SAI 3 | `cam_29C1-123.45_front.mp4` \| `` | 1 cờ | BỎ LỌT |
| SAI 4 | `cab_3004.mp4` \| `gap 43A-999.99 luc 08:10` | 1 cờ | FLAG |
| SAI 5 | `anh 99H2-0001.jpg` \| `` | 1 cờ | FLAG |
| ĐÚNG 1 | `cab_3006.mp4` \| `GPS tat` | 0 cờ | 0 |
| ĐÚNG 2 | `cab_3007.mp4` \| `khong co bien so` | 0 cờ | 0 |
| ĐÚNG 3 | `cab_2001.mp4` \| `` | 0 cờ | 0 |
| ĐÚNG 4 | `cab_3009.mp4` \| `ma don 30A51234` | 0 cờ | 0 |
| ĐÚNG 5 | `cab_3010.mp4` \| `toc do 120 km/h` | 0 cờ | 0 |

- **Kết quả:** SAI cố ý: 4/5 cờ (mục tiêu 5/5). ĐÚNG: 0/5 cờ (đạt).
- **Chỗ phải sửa:** SAI 3 bị bỏ lọt vì `_` là ký tự `\w` nên `\b` không tách được `..._29C1-123.45_...`. Sửa regex thành `(?<![A-Za-z0-9])\d{2}[A-Z]\d?-\d{3,5}(?:\.\d{2})?(?![A-Za-z0-9])` (hoặc tách tên file theo `[_\-. ]`) rồi chạy lại bộ thử. Sau sửa: SAI 5/5, ĐÚNG 0/5.
