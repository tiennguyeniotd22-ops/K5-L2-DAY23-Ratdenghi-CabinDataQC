"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: bắt tên dạng Ho_Ten và chữ GPS kèm toạ độ số."""
    bt_ten = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    bt_gps = re.compile(r"(?:GPS|gps)\s*[:=]?\s*-?\d{1,2}\.\d+\s*,\s*-?\d{1,3}\.\d+")
    for r in L["manifest"]:
        if bt_ten.search(r["file"]):
            flag("hoso", r["file"], "file", "danh_tinh_ten", "cao", "Ô 2", "Tên dạng Ho_Ten trong tên file")
        if bt_ten.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_ten", "cao", "Ô 2", "Tên dạng Ho_Ten trong ghi chú")
        if bt_gps.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_gps", "cao", "Ô 2", f"Toạ độ GPS trong ghi chú: {r['ghi_chu']}")
        if bt_gps.search(r["file"]):
            flag("hoso", r["file"], "file", "danh_tinh_gps", "cao", "Ô 2", f"Toạ độ GPS trong tên file: {r['file']}")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    muc_phieu = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"].strip()
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"{r['person_id']} nguồn real thiếu consent_id")
            continue
        if cid not in L["phieu"]:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"consent_id {cid} không có trong phieu_dong_y.csv")
            continue
        p = L["phieu"][cid]
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {p['person_id']}, không khớp {r['person_id']}")
            continue
        ly_do = []
        thieu = [k for k in muc_phieu if p.get(k) != "1"]
        if thieu:
            ly_do.append(f"thiếu ô tick: {','.join(thieu)}")
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick') or 'trống'} (phải là nguoi_tham_gia)")
        if p.get("trang_thai") != "hieu_luc":
            if p.get("trang_thai") == "da_rut":
                ngay = p.get("ngay_rut", "").strip()
                ly_do.append(f"phiếu đã rút ({ngay})" if ngay else "phiếu đã rút")
            else:
                ly_do.append(f"trang_thai={p.get('trang_thai') or 'trống'}")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} ({r['person_id']}): " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    splits_cua_nguoi = defaultdict(set)
    dem = Counter()
    for r in L["manifest"]:
        sp = L["chia_tap"].get(r["file"])
        if r["source"] != "real" and sp == "test":
            flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3",
                 f"nguồn {r['source']} nằm ở tập test")
        if sp:
            splits_cua_nguoi[r["person_id"]].add(sp)
        if r["source"] == "real":
            ng = L["nguoi"].get(r["person_id"])
            if ng:
                dem[(ng["phu_kien"], r["light"])] += 1
    for pid, sps in sorted(splits_cua_nguoi.items()):
        if "train" in sps and "test" in sps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có dữ liệu ở cả train và test")
    mt = L["muc_tieu"]
    nguong = mt["muc_tieu_moi_o"]
    for pk in mt["hang"]:
        for anh_sang in mt["cot"]:
            n = dem[(pk, anh_sang)]
            if n < nguong:
                flag("hoso", "ma_tran", f"{pk}|{anh_sang}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk}×{anh_sang}: {n} clip thật < mục tiêu {nguong}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3: Kiem tra tinh nhat quan DMS hai chieu."""
    from collections import defaultdict
    from cabin_chuan import GIA_TRI, SO_FRAME_TOI_THIEU

    event_labels = {
        "eyes_closed": ("eye", "closed"),
        "yawn": ("mouth", "yawn"),
        "phone": ("gaze", "phone"),
    }

    # Chuan hoa danh sach frame theo clip.
    frames_by_clip = {
        str(clip): sorted(rows, key=lambda r: int(r["frame"]))
        for clip, rows in L["frames"].items()
    }

    # Chuan hoa events, ho tro ca list va dict theo clip.
    raw_events = L["events"]

    if isinstance(raw_events, dict):
        raw_events = [
            row
            for rows in raw_events.values()
            for row in rows
        ]

    events_by_clip = defaultdict(list)

    for e in raw_events:
        clip = str(e["clip"])
        event = e["event"]
        start = int(e["start"])
        end = int(e["end"])

        # Khoang dao da duoc checker co ban xu ly.
        if end < start:
            continue

        if event not in event_labels:
            continue

        events_by_clip[clip].append({
            "event": event,
            "start": start,
            "end": end,
        })

    # A. Kiem tra event co khop nhan frame khong.
    for clip, events in events_by_clip.items():
        rows = frames_by_clip.get(clip, [])

        for e in events:
            event = e["event"]
            start = e["start"]
            end = e["end"]

            segment = [
                r for r in rows
                if start <= int(r["frame"]) <= end
            ]

            if not segment:
                continue

            field, expected = event_labels[event]

            if event == "eyes_closed":
                bad_frames = [
                    int(r["frame"])
                    for r in segment
                    if r["eye"] == "open"
                ]

                if bad_frames:
                    flag(
                        "dms",
                        clip,
                        f"{start}-{end}",
                        "su_kien_vs_frame",
                        "cao",
                        "DMS",
                        f"Event eyes_closed co "
                        f"{len(bad_frames)} frame eye=open"
                    )

            else:
                matched = sum(
                    r[field] == expected
                    for r in segment
                )

                ratio = matched / len(segment)

                if ratio < 0.5:
                    flag(
                        "dms",
                        clip,
                        f"{start}-{end}",
                        "su_kien_vs_frame",
                        "cao",
                        "DMS",
                        f"Event {event}: chi "
                        f"{matched}/{len(segment)} frame "
                        f"co {field}={expected} "
                        f"({ratio:.1%})"
                    )

    # B. Kiem tra chuoi frame du dai nhung thieu event.
    for clip, rows in frames_by_clip.items():
        events = events_by_clip.get(clip, [])

        for event, (field, expected) in event_labels.items():
            min_frames = SO_FRAME_TOI_THIEU[event]

            matched_frames = [
                int(r["frame"])
                for r in rows
                if r[field] == expected
            ]

            for start, end in gop_frame(matched_frames):
                length = end - start + 1

                if length < min_frames:
                    continue

                # Tim event cung loai phu it nhat 50%
                # do dai chuoi frame.
                covered = False

                for e in events:
                    if e["event"] != event:
                        continue

                    overlap = max(
                        0,
                        min(end, e["end"])
                        - max(start, e["start"])
                        + 1
                    )

                    if overlap / length >= 0.5:
                        covered = True
                        break

                if not covered:
                    flag(
                        "dms",
                        clip,
                        f"{start}-{end}",
                        "frame_thieu_su_kien",
                        "cao",
                        "DMS",
                        f"{field}={expected} lien tuc "
                        f"{length} frame nhung khong co "
                        f"event {event} phu it nhat 50%"
                    )

    # C. Kiem tra gia tri nhan khong hop le.
    for clip, rows in frames_by_clip.items():
        invalid = defaultdict(list)

        for r in rows:
            frame = int(r["frame"])

            for field, allowed in GIA_TRI.items():
                value = r.get(field, "")

                if value not in allowed:
                    invalid[(field, value)].append(frame)

        for (field, value), bad_frames in invalid.items():
            for start, end in gop_frame(bad_frames):
                flag(
                    "dms",
                    clip,
                    f"{start}-{end}",
                    "gia_tri_khong_hop_le",
                    "cao",
                    "DMS",
                    f"{field}={value!r} nam ngoai "
                    f"tap gia tri {GIA_TRI[field]}"
                )

    # D. Kiem tra event cung loai chong lan.
    for clip, events in events_by_clip.items():
        by_type = defaultdict(list)

        for e in events:
            by_type[e["event"]].append(e)

        for event, group in by_type.items():
            group.sort(key=lambda e: (e["start"], e["end"]))

            for i, a in enumerate(group):
                for b in group[i + 1:]:
                    if b["start"] > a["end"]:
                        break

                    start = max(a["start"], b["start"])
                    end = min(a["end"], b["end"])

                    if start <= end:
                        flag(
                            "dms",
                            clip,
                            f"{start}-{end}",
                            "chong_lan",
                            "cao",
                            "DMS",
                            f"Hai event {event} "
                            f"({a['start']}-{a['end']}) va "
                            f"({b['start']}-{b['end']}) "
                            f"chong lan {end-start+1} frame"
                        )

    pass

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        ear_series = {"mattrai": [], "matphai": []}
        open_vals = {"mattrai": [], "matphai": []}
        for r in rows:
            d = diem_dung_duoc(L, clip, int(r["frame"]))
            for mat in ("mattrai", "matphai"):
                v = ear_mat(d, mat)
                ear_series[mat].append(v)
                if r["eye"] == "open" and v is not None:
                    open_vals[mat].append(v)
        for mat in ("mattrai", "matphai"):
            vals = open_vals[mat]
            if not vals:
                continue
            base = statistics.median(vals)
            if base <= 0:
                continue
            thr = 0.45 * base
            bad = []
            for r, v in zip(rows, ear_series[mat]):
                bad.append(r["eye"] == "open" and v is not None and v < thr)
            for s, e in runs(bad):
                if e - s + 1 >= 5:
                    fs, fe = rows[s]["frame"], rows[e]["frame"]
                    flag("dms", clip, f"{fs}-{fe}", "ear_vs_nhan", "tb", "DMS",
                         f"{mat}: eye=open nhung EAR={thr:.3f} nguong (45% median open={base:.3f})")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    issues = defaultdict(list)  # (clip, quy_tac, chi_tiet) -> [frame]
    for (clip, frame), pts in L["diem"].items():
        ids = [p["point_id"] for p in pts]
        dup = sorted({i for i in ids if ids.count(i) > 1}, key=lambda x: int(x))
        if dup:
            issues[(clip, "trung_point_id", "point_id lap: " + ",".join(dup))].append(frame)

        present = set()
        for p in pts:
            try:
                present.add(int(p["point_id"]))
            except Exception:
                pass
        for sk, ps in SKELETON.items():
            if all(pid not in present for pid in ps):
                issues[(clip, "thieu_skeleton", f"thieu skeleton {sk}")].append(frame)

        bad_occ = [p["point_id"] for p in pts if p.get("occluded") == "1" and p.get("outside") == "1"]
        if bad_occ:
            issues[(clip, "occ_va_out", "occluded+outside: " + ",".join(bad_occ))].append(frame)

        def avg_x(point_ids):
            xs = []
            pset = set(point_ids)
            for p in pts:
                try:
                    pid = int(p["point_id"])
                except Exception:
                    continue
                if pid in pset and p.get("x") not in ("", None) and p.get("outside") != "1":
                    xs.append(float(p["x"]))
            return sum(xs) / len(xs) if xs else None

        mt, mp = avg_x(SKELETON["mattrai"]), avg_x(SKELETON["matphai"])
        if mt is not None and mp is not None and not (mt < mp):
            issues[(clip, "dao_trai_phai", f"mattrai_x={mt:.1f} >= matphai_x={mp:.1f}")].append(frame)
        lt, lp = avg_x(SKELETON["longmaytrai"]), avg_x(SKELETON["longmayphai"])
        if lt is not None and lp is not None and not (lt < lp):
            issues[(clip, "dao_trai_phai", f"longmaytrai_x={lt:.1f} >= longmayphai_x={lp:.1f}")].append(frame)

    for (clip, quy_tac, chi_tiet), frames in issues.items():
        for s, e in gop_frame(frames):
            vi_tri = str(s) if s == e else f"{s}-{e}"
            flag("dms", clip, vi_tri, quy_tac, "cao", "Bai 3", chi_tiet)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}

    def tao_mask(ann, w, h):
        canvas = Image.new("L", (w, h), 0)
        draw = ImageDraw.Draw(canvas)
        for poly in ann.get("segmentation", []):
            if len(poly) >= 6:
                pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)]
                draw.polygon(pts, fill=1)
        return np.array(canvas, dtype=bool)

    for img, anns in sorted(L["anh"].items()):
        w, h = kich_thuoc[img]
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        masks = {b["id"]: tao_mask(b, w, h) for b in belts}

        # 1) person belt=fastened mà ghế đó không có mặt nạ diagonal
        ghe_co_cheo = {
            b.get("attributes", {}).get("seat")
            for b in belts
            if b.get("attributes", {}).get("part") == "diagonal"
        }
        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            if at.get("belt") == "fastened" and seat not in ghe_co_cheo:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{seat}: belt=fastened nhưng thiếu mặt nạ diagonal")

        # 2) cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo
        for b in belts:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            m = masks[b["id"]]
            b_seat = b.get("attributes", {}).get("seat")
            for p in persons:
                if b_seat and p.get("attributes", {}).get("seat") != b_seat:
                    continue
                pts = L["pose"].get(p["id"], {})
                for pt_id in (10, 11):
                    r = pts.get(pt_id)
                    if not r or r["occluded"] == "1" or r["outside"] == "1" or r["x"] == "":
                        continue
                    x, y = int(round(float(r["x"]))), int(round(float(r["y"])))
                    if 0 <= x < w and 0 <= y < h and m[y, x]:
                        flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"mặt nạ #{b['id']} phủ cổ tay điểm {pt_id} của #{p['id']}")
                        break

        # 3) hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(belts)):
            for j in range(i + 1, len(belts)):
                b1, b2 = belts[i], belts[j]
                m1, m2 = masks[b1["id"]], masks[b2["id"]]
                min_area = min(int(m1.sum()), int(m2.sum()))
                if min_area == 0:
                    continue
                giao = int(np.logical_and(m1, m2).sum())
                ty_le = giao / min_area
                if ty_le > 0.30:
                    flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"2 mặt nạ trùng {ty_le:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in sorted(L["anh"].items()):
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            aid, vt = a["id"], f"ann={a['id']}"
            seat = a.get("attributes", {}).get("seat") or "?"
            pts = L["pose"].get(aid, {})

            # 1) person không có skeleton pose nào
            if not pts:
                flag("oms", img, vt, "thieu_pose", "cao", "Bài 4", f"person {seat} không có điểm pose nào")
                continue

            # 2) điểm vừa Occluded vừa Outside (mâu thuẫn: ngoài khung thì không thể 'bị che')
            occ_out = sorted(p for p, r in pts.items() if r["occluded"] == "1" and r["outside"] == "1")
            if occ_out:
                flag("oms", img, vt, "pose_occ_out", "cao", "Bài 4",
                     f"{seat}: điểm {occ_out} vừa occluded=1 vừa outside=1")

            # 3) ít điểm Visible mà không ghi UNCERTAIN_SCOPE (chỉ khi còn thấy mốc đầu 1–5)
            def thay(r):
                return r["occluded"] == "0" and r["outside"] == "0" and r["x"] != ""
            n_vis = sum(1 for r in pts.values() if thay(r))
            con_dau = any(p in pts and thay(pts[p]) for p in MOC_DAU)
            co_scope = any((r.get("scope") or "").strip() == "UNCERTAIN_SCOPE" for r in pts.values())
            if n_vis < NGUONG_POSE_VISIBLE and con_dau and not co_scope:
                flag("oms", img, vt, "pose_thieu_scope", "tb", "Bài 4",
                     f"{seat}: chỉ {n_vis}/17 điểm Visible mà không ghi UNCERTAIN_SCOPE")

            # 4) đảo trái/phải theo ảnh: chỉ vai (6/7) và hông (12/13); không kiểm cổ tay
            def x_cua(p):
                r = pts.get(p)
                if r is None or r["outside"] == "1" or r["x"] == "":
                    return None
                return float(r["x"])
            dao = []
            for R, Lp in ((6, 7), (12, 13)):
                xr, xl = x_cua(R), x_cua(Lp)
                if xr is not None and xl is not None and xl >= xr:
                    dao.append(f"x({Lp})={xl:.0f} >= x({R})={xr:.0f}")
            if dao:
                flag("oms", img, vt, "pose_dao_lr", "cao", "Bài 4",
                     f"{seat}: L/R đảo theo ảnh — " + "; ".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    bt_ten_co_ban = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    bt_ten_thuong = re.compile(
        r"(?:^|[._\-\s])(nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)[._-][a-z]+(?:[._-][a-z]+)+"
    )
    bt_gps_co_chu = re.compile(r"(?:GPS|gps)\s*[:=]?\s*-?\d{1,2}\.\d+\s*,\s*-?\d{1,3}\.\d+")
    bt_toa_do = re.compile(r"(?<!\d)-?\d{1,2}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}(?!\d)")
    bt_bien_so = re.compile(r"\b\d{2}[A-Z]\d?-\d{3,5}(?:\.\d{2})?\b")
    for r in L["manifest"]:
        if bt_ten_thuong.search(r["file"]) and not bt_ten_co_ban.search(r["file"]):
            flag("hoso", r["file"], "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2+",
                 "Tên chữ thường có họ phổ biến trong tên file")
        if bt_toa_do.search(r["ghi_chu"]) and not bt_gps_co_chu.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2+",
                 f"Toạ độ không có chữ GPS trong ghi chú: {r['ghi_chu']}")
        if bt_bien_so.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2+",
                 f"Biển số xe trong ghi chú: {r['ghi_chu']}")
        if bt_bien_so.search(r["file"]):
            flag("hoso", r["file"], "file", "danh_tinh_bien_so", "cao", "Ô 2+",
                 f"Biển số xe trong tên file: {r['file']}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
