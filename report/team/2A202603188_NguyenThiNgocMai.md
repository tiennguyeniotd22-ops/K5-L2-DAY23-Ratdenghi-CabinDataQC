# Báo cáo cá nhân · Day 23

- MSSV: 2A202603188
- Họ và tên: Nguyễn Thị Ngọc Mai
- Tên nhóm: Ratdenghi

## Phần việc và bằng chứng

### 1. Phần việc được giao

Phụ trách TODO-3 trong `src/kiem_cabin.py`: kiểm tra tính nhất quán hai chiều giữa sự kiện DMS trong `events.csv` và nhãn từng frame trong `frames.csv`.

Đã triển khai bốn nhóm quy tắc:
- `su_kien_vs_frame`: phát hiện sự kiện không khớp nhãn frame.
- `frame_thieu_su_kien`: phát hiện chuỗi nhãn đủ thời lượng nhưng thiếu sự kiện tương ứng.
- `gia_tri_khong_hop_le`: phát hiện giá trị thuộc tính nằm ngoài tập `GIA_TRI`.
- `chong_lan`: phát hiện các sự kiện cùng loại, cùng clip bị chồng lấn.

Các quy tắc sử dụng ngưỡng 16 frame đối với eyes_closed, 30 frame đối với yawn và phone, tính cả frame bắt đầu và kết thúc.

### 2. Kết quả trên lô luyện CAB-L01

| Chỉ số | Trước TODO-3 | Sau TODO-3 |
|---|---:|---:|
| Tổng số cờ | 30 | 36 |
| Cờ đúng riêng biệt | 8 | 11 |
| Cờ trùng | 0 | 1 |
| Cờ nhầm | 22 | 24 |
| Precision | 26,7% | 31,4% |
| Recall | 30,8% | 42,3% |

Sau khi bổ sung TODO-3, script phát hiện thêm 3 lỗi riêng biệt, precision tăng 4,7 điểm phần trăm và recall tăng 11,5 điểm phần trăm.

Đây là kết quả tại thời điểm triển khai riêng TODO-3, trước khi tích hợp đầy đủ các phần việc của nhóm.

### 3. Kết quả tự kiểm

File kiểm thử: `tests/test_todo3_mai.py`.

| Ca thử | Kết quả |
|---|---|
| Event eyes_closed chứa frame open | PASS |
| Event eyes_closed hợp lệ | PASS |
| Closed 16 frame thiếu event | PASS |
| Closed có event đầy đủ | PASS |
| Nhãn eye không hợp lệ | PASS |
| Nhãn thuộc tập GIA_TRI | PASS |
| Hai event yawn chồng lấn | PASS |
| Hai event yawn liền kề | PASS |
| Closed 15 frame | PASS |
| Event phủ đúng 50% | PASS |

Tổng kết: 10/10 ca PASS, 0 FAIL. Kết quả vẫn đạt 10/10 sau khi rebase với nhánh main.

### 4. Kết quả trên lô chấm CAB-B01

TODO-3 phát hiện 9 cờ:

| Mã quy tắc | Số cờ |
|---|---:|
| su_kien_vs_frame | 4 |
| frame_thieu_su_kien | 3 |
| gia_tri_khong_hop_le | 1 |
| chong_lan | 1 |
| Tổng | 9 |

Đã đối chiếu dữ liệu frame, bảng sự kiện và ảnh đại diện, ghi nhận 9 cờ vi phạm quy tắc nhất quán dữ liệu.

Bằng chứng:

- `ket-qua/issue_dms_mai.csv`: 9 issue từ MAI-001 đến MAI-009.
- `ket-qua/issue/mai_dms_01.png` đến `mai_dms_09.png`: 9 ảnh bằng chứng.
- Commit code TODO-3: `60c4d14`.
- Commit issue và ảnh: `969d53b`.

Sau khi đồng bộ code mới của nhóm, script tạo 115 cờ trên CAB-B01 tại thời điểm kiểm tra. Cả 9 issue DMS vẫn khớp chính xác với report tái tạo theo phần, mã clip, khoảng frame và mã quy tắc.

### 5. Hạn chế

Trên lô luyện, TODO-3 tạo một cờ trùng và hai cờ không khớp đáp án. Một số cờ có thể phát sinh từ cùng nguyên nhân gốc, chẳng hạn event bị đảo khoảng hoặc event quá ngắn.

Bộ tự kiểm xác nhận sự xuất hiện của mã quy tắc mục tiêu, chưa bao phủ toàn bộ trường hợp biên và chưa kiểm tra đầy đủ mọi nội dung của cờ.

## Điều rút ra

Qua bài thực hành, em nhận thấy cờ QC chỉ là dấu hiệu cần kiểm tra, không phải kết luận tự động về cách sửa nhãn. Em rút ra rằng cần kết hợp kiểm tra tự động với xác nhận thủ công, phân biệt số cờ với số nguyên nhân lỗi, và giữ nguyên dữ liệu gốc để đảm bảo khả năng tái tạo kết quả QC.