# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Vũ Tuyết Trinh (tổng hợp), cả nhóm   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

> **BẢN NHÁP.** Số liệu dưới đây lấy từ `ket-qua/report_CAB-B01.csv` khi fork mới có TODO-4, 5, 7
> (TODO-1, 2, 3, 6 chưa ghép; hồ sơ vẫn dùng checker thiếu phiếu cơ bản). Chạy lại script sau khi ghép đủ
> rồi cập nhật các ô đánh dấu (*). Xoá dòng này trước khi nộp.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 59 (*) | 59 (*) |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 70 (*) | 67 (*) |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 7 (*) | 6 (*) |
| **Tổng** | | **136 (*)** | **132 (*)** |

Chi tiết OMS hiện có: `trung_ghe` 1, `tre_ghe_lai` 1, `thieu_thuoc_tinh` 1, `pose_dao_lr` 1, `pose_occ_out` 1,
`pose_thieu_scope` 1, `thieu_pose` 1. TODO-6 (mặt nạ dây) sẽ thêm cờ `thieu_mat_na`, `mat_na_phu_tay`, `mat_na_trung`.

## 2. Người xem gì
- Đã mở ảnh/video: … cờ (*) (cách chọn: **tất cả cờ OMS mức cao** + mẫu ở hồ sơ và DMS, mỗi mã quy tắc ít nhất 1–2 cờ; tổng ít nhất 20 cờ).
  - Phần pose (Bài 4) đã mở đủ 4/4 cờ bằng `xem.py oms`: 4 lỗi thật, 0 hợp lệ (I-P01–I-P04, ảnh trong `ket-qua/issue/`).
- Trong số đã mở: … lỗi thật, … hợp lệ  ->  precision ước lượng = … % (*).
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): … mục (*), thấy … lỗi -> ước lượng lỗi lọt ≈ …
  (đề xuất: mở 5 ảnh OMS và 2 clip DMS không có cờ, chọn ngẫu nhiên).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được:
  - Pose đặt đúng thứ tự trái/phải nhưng sai chỗ, hoặc gán nhầm sang người ghế bên: TODO-7 chỉ so x vai 6/7 và hông 12/13.
  - Box person không khớp pose (ví dụ ảnh 28, ann=194 box chỉ ôm đầu): chưa có quy tắc kiểm.
  - Box lỏng/chặt, nhãn thiếu hẳn (không có box nào), seat gán theo đầu thay vì theo hông: thuộc quy tắc nâng cao, chưa làm.
- Quy tắc còn báo nhầm nhiều:
  - `dao_trai_phai` (TODO-5) ra 62 cờ trên CAB-B01 và 62 cờ trên lô luyện → nghi cờ nhầm hàng loạt hoặc chưa gộp frame
    liền nhau bằng `gop_frame()`. Cần xem lại trước khi nộp.
  - `thieu_phieu` (checker cơ bản) ra 56 cờ vì cờ cả clip synthetic không cần phiếu → thay bằng TODO-1 và bỏ lời gọi
    `hoso_thieu_phieu_co_ban` trong `main()`.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định (đề xuất, chờ cả nhóm chốt): **Hold** (*)
- Lý do (dẫn mã issue):
  - Lỗi nhãn pose đã xác nhận trên ảnh: I-P04 (`thieu_pose`, ảnh 31 ann=206), I-P01 (`pose_dao_lr`, ảnh 23 ann=160),
    I-P02 (`pose_occ_out`, ảnh 26 ann=180), I-P03 (`pose_thieu_scope`, ảnh 28 ann=194). Các lỗi này khu trú ở
    từng annotation, sửa được trong lô, không phải lỗi hệ thống của guideline → chưa cần Rework toàn lô.
  - Lỗi OMS Bài 1/Bài 2 và hồ sơ (phiếu, chia tập): … (*) điền mã issue từ `ket-qua/issue_list.csv`.
    **Nếu có clip real thiếu phiếu hợp lệ hoặc phiếu bị rút** thì giữ lô (Hold) đến khi loại clip đó.
  - Chuyển sang **Rework** nếu tỉ lệ lỗi thật ở mẫu kiểm tay ngoài cờ cao, hoặc một lỗi lặp lại trên nhiều người gán
    (ví dụ đảo L/R hàng loạt sau khi đã loại cờ nhầm của `dao_trai_phai`).
- Việc phải xong trước khi gửi khách:
  1. Sửa 4 nhãn pose I-P01–I-P04 và chạy lại `todo7_bai4_pose` không còn cờ.
  2. Sửa các lỗi OMS/DMS đã xác nhận trong `issue_list.csv` (*).
  3. Loại hoặc bổ sung phiếu cho mọi clip real có lỗi phiếu; synthetic không nằm ở test, không có người lẫn train/test (*).
  4. Chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` trên bản code cuối và cập nhật Ô 4.
