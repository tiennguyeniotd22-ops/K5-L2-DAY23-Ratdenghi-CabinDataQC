"""Tests for the Day 23 grading and viewer regressions."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)


class HosoRulesTest(unittest.TestCase):
    def _valid_phieu(self, cid="C001", pid="P001", **overrides):
        base = {
            "consent_id": cid, "person_id": pid, "phien_ban": "v2",
            "muc_dich": "1", "du_lieu": "1", "thoi_han": "1",
            "rut_lai": "1", "lien_he": "1", "don_vi": "1",
            "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc", "ngay_rut": "",
        }
        base.update(overrides)
        return base

    def test_todo1_valid_real_and_synth_without_consent(self):
        L = {
            "manifest": [
                {"file": "cab_001.mp4", "person_id": "P001", "source": "real", "consent_id": "C001", "ghi_chu": ""},
                {"file": "syn_001.png", "person_id": "SYN-1", "source": "synth", "consent_id": "", "ghi_chu": ""},
            ],
            "phieu": {"C001": self._valid_phieu()},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(L)
            self.assertEqual(qc.FLAGS, [])

    def test_todo1_detects_missing_missing_id_wrong_person_and_invalid_consent(self):
        L = {
            "manifest": [
                {"file": "a.mp4", "person_id": "P001", "source": "real", "consent_id": "", "ghi_chu": ""},
                {"file": "b.mp4", "person_id": "P001", "source": "real", "consent_id": "C999", "ghi_chu": ""},
                {"file": "c.mp4", "person_id": "P002", "source": "real", "consent_id": "C001", "ghi_chu": ""},
                {"file": "d.mp4", "person_id": "P003", "source": "real", "consent_id": "C003", "ghi_chu": ""},
                {"file": "e.mp4", "person_id": "P004", "source": "real", "consent_id": "C004", "ghi_chu": ""},
                {"file": "f.mp4", "person_id": "P005", "source": "real", "consent_id": "C005", "ghi_chu": ""},
            ],
            "phieu": {
                "C001": self._valid_phieu("C001", "P001"),
                "C003": self._valid_phieu("C003", "P003", lien_he="0"),
                "C004": self._valid_phieu("C004", "P004", nguoi_tick="nhan_vien"),
                "C005": self._valid_phieu("C005", "P005", trang_thai="da_rut", ngay_rut="2026-12-01"),
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(L)
            got = [(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS]
            self.assertEqual(got, [
                ("a.mp4", "consent_id", "thieu_phieu"),
                ("b.mp4", "consent_id", "phieu_khong_ton_tai"),
                ("c.mp4", "consent_id", "phieu_sai_nguoi"),
                ("d.mp4", "consent_id", "phieu_khong_hop_le"),
                ("e.mp4", "consent_id", "phieu_khong_hop_le"),
                ("f.mp4", "consent_id", "phieu_khong_hop_le"),
            ])

    def test_todo2_splits_and_coverage_matrix_valid_and_invalid(self):
        L_ok = {
            "manifest": [
                {"file": "c1.mp4", "person_id": "P001", "light": "ngay", "source": "real"},
                {"file": "c2.mp4", "person_id": "P002", "light": "ngay", "source": "real"},
                {"file": "s1.png", "person_id": "SYN-1", "light": "ngay", "source": "synth"},
            ],
            "chia_tap": {"c1.mp4": "train", "c2.mp4": "test", "s1.png": "train"},
            "nguoi": {"P001": {"phu_kien": "kinh"}, "P002": {"phu_kien": "kinh"}},
            "muc_tieu": {"muc_tieu_moi_o": 2, "hang": ["kinh"], "cot": ["ngay"]},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo2_hoso_chia_tap_ma_tran(L_ok)
            self.assertEqual(qc.FLAGS, [])

        L_bad = {
            "manifest": [
                {"file": "c1.mp4", "person_id": "P001", "light": "ngay", "source": "real"},
                {"file": "c2.mp4", "person_id": "P001", "light": "ngay", "source": "real"},
                {"file": "s1.png", "person_id": "SYN-1", "light": "dem", "source": "synth"},
                {"file": "s2.png", "person_id": "SYN-2", "light": "dem", "source": "synth"},
            ],
            "chia_tap": {"c1.mp4": "train", "c2.mp4": "test", "s1.png": "test", "s2.png": "train"},
            "nguoi": {"P001": {"phu_kien": "kinh"}, "SYN-1": {"phu_kien": "kinh"}, "SYN-2": {"phu_kien": "kinh"}},
            "muc_tieu": {"muc_tieu_moi_o": 2, "hang": ["kinh"], "cot": ["ngay", "dem"]},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo2_hoso_chia_tap_ma_tran(L_bad)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("s1.png", "split", "synth_trong_test"),
                ("P001", "split", "ro_ri_nguoi"),
                ("ma_tran", "kinh|dem", "o_thieu"),
            })

    def test_identity_basic_and_advanced_rules(self):
        L = {
            "manifest": [
                {"file": "cab_2019.mp4", "ghi_chu": "GPS tắt khi thu"},
                {"file": "Nguyen_Van_An_ngap.mp4", "ghi_chu": ""},
                {"file": "cab_2252.mp4", "ghi_chu": "GPS 21.0285,105.8542 bãi thử"},
                {"file": "tran.thi.binh_dms03.mp4", "ghi_chu": ""},
                {"file": "cab_2078.mp4", "ghi_chu": "bãi thử 21.0131, 105.7768"},
                {"file": "cab_2276.mp4", "ghi_chu": "xe 30A-512.34, cửa trái"},
            ]
        }
        with patch.object(qc, "FLAGS", []):
            qc.hoso_danh_tinh_co_ban(L)
            qc.tuychon_danh_tinh_nang_cao(L)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("Nguyen_Van_An_ngap.mp4", "file", "danh_tinh_ten"),
                ("cab_2252.mp4", "ghi_chu", "danh_tinh_gps"),
                ("tran.thi.binh_dms03.mp4", "file", "danh_tinh_ten_nang_cao"),
                ("cab_2078.mp4", "ghi_chu", "danh_tinh_gps_nang_cao"),
                ("cab_2276.mp4", "ghi_chu", "danh_tinh_bien_so"),
            })


class OmsTodo6Test(unittest.TestCase):
    def _base_L(self, annotations, pose=None):
        return {
            "ten_lop": {1: "person", 4: "seatbelt"},
            "coco": {"images": [{"id": 1, "width": 200, "height": 200}]},
            "anh": {1: annotations},
            "pose": pose or {},
        }

    def test_todo6_valid_and_occluded_wrist_not_flagged(self):
        anns = [
            {"id": 10, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
            {
                "id": 11,
                "category_id": 4,
                "segmentation": [[20, 20, 80, 20, 80, 80, 20, 80]],
                "attributes": {"part": "diagonal", "seat": "S1"},
            },
            {
                "id": 12,
                "category_id": 4,
                "segmentation": [[100, 100, 150, 100, 150, 150, 100, 150]],
                "attributes": {"part": "lap", "seat": "S1"},
            },
        ]
        pose = {
            10: {
                10: {"x": "10", "y": "10", "occluded": "0", "outside": "0"},
                11: {"x": "50", "y": "50", "occluded": "1", "outside": "0"},
            }
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(self._base_L(anns, pose))
            self.assertEqual(qc.FLAGS, [])

    def test_todo6_detects_missing_mask_wrist_overlap_and_mask_overlap(self):
        anns = [
            {"id": 10, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
            {"id": 20, "category_id": 1, "attributes": {"seat": "S2", "belt": "fastened"}},
            {
                "id": 11,
                "category_id": 4,
                "segmentation": [[20, 20, 80, 20, 80, 80, 20, 80]],
                "attributes": {"part": "diagonal", "seat": "S1"},
            },
            {
                "id": 12,
                "category_id": 4,
                "segmentation": [[30, 30, 90, 30, 90, 90, 30, 90]],
                "attributes": {"part": "lap", "seat": "S1"},
            },
        ]
        pose = {
            10: {
                10: {"x": "50", "y": "50", "occluded": "0", "outside": "0"},
            }
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(self._base_L(anns, pose))
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("1", "ann=20", "thieu_mat_na"),
                ("1", "ann=11;10", "mat_na_phu_tay"),
                ("1", "ann=11;12", "mat_na_trung"),
            })


if __name__ == "__main__":
    unittest.main()
