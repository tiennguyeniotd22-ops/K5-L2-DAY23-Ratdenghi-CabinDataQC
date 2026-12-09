# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: **Ratdenghi**
- Level/lớp: **K5 - L2**
- URL fork public: https://github.com/tiennguyeniotd22-ops/K5-L2-DAY23-Ratdenghi-CabinDataQC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603120 | Nguyễn Anh Tiến | TODO-1, TODO-2 (hồ sơ, chia tập, ma trận phủ), danh tính nâng cao, điều phối, tích hợp code | Tự kiểm: 12/12 unit test (`HosoRulesTest`) + lô luyện 11/11 lỗi `hoso`, 0 cờ nhầm |
| 2A202603188 | Nguyễn Thị Ngọc Mai | TODO-3 (DMS sự kiện ↔ nhãn frame) | Tự kiểm: 10/10 ca thử PASS, lô luyện phát hiện thêm 3 lỗi riêng biệt, 9/9 issue khớp report CAB-B01 sau tích hợp |
| 2A202603125| Lê Trung Sang | TODO-4, TODO-5 (EAR, landmark mặt), `prompt_ai.md` | Kết quả: CAB-B01 sinh 68 cờ TODO-4/5 (ear_vs_nhan 3, dao_trai_phai 62, trung_point_id 1, thieu_skeleton 1, occ_va_out 1); lô luyện khớp đáp án 3/3 (dao_trai_phai, occ_va_out, trung_point_id), 0 cờ nhầm; `prompt_ai.md` có 5 ca sai/5 đúng và kết quả sửa. |
| 2A202603077 | Lương Hoàng Bảo Trân | TODO-6 (mặt nạ dây), xác nhận cờ OMS mức cao, `issue_list.csv` | Tự kiểm: 2/2 unit test (`OmsTodo6Test`) + lô luyện 2/2 lỗi mặt nạ dây + mở ảnh xác nhận 11/11 cờ OMS mức cao trên CAB-B01 |
| 2A202603164 | Vũ Tuyết Trinh | TODO-7 (pose 17 điểm), Ô 4 `group_report.md`, lý do quyết định lô | Tự kiểm: 10 ca pose (5 sai, 5 đúng) + lô luyện 2/2 lỗi pose, 0 cờ nhầm |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Tiến | `src/kiem_cabin.py`, `tests/test_qc.py`, `TEAM.md`, `report/team/2A202603120_NguyenAnhTien.md` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Trân (điều phối) & cả nhóm | `ket-qua/issue_list.csv`, `ket-qua/issue_pose_trinh.csv`, `ket-qua/issue_dms_mai.csv`, bảng xác nhận `hoso` trong `report/team/2A202603120_NguyenAnhTien.md` |
| Tổng hợp Ô 4 và quyết định lô | Trinh | `report/team/group_report.md`, `ket-qua/issue_pose_trinh.csv` |
| Soát fork và hồ sơ nộp | Tiến & cả nhóm | Fork public, `ket-qua/report_CAB-B01.csv`, `report/team/<MSSV>_<HoTen>.md`, Ô 5 nộp riêng LMS |
