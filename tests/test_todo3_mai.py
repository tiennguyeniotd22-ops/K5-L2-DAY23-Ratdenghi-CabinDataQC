
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import kiem_cabin as qc


def make_frames(n=60, **kwargs):
    rows = []

    for i in range(n):
        row = {
            "clip": "test_clip",
            "frame": str(i),
            "eye": "open",
            "mouth": "closed",
            "head": "front",
            "gaze": "road",
            "can_review": "0",
        }

        row.update(kwargs)
        rows.append(row)

    return rows


def make_event(event, start, end):
    return {
        "clip": "test_clip",
        "event": event,
        "start": str(start),
        "end": str(end),
    }


def check_case(name, frames, events, code, expected):
    qc.FLAGS.clear()

    data = {
        "frames": {"test_clip": frames},
        "events": events,
    }

    qc.todo3_dms_su_kien_vs_frame(data)

    found = any(
        f["quy_tac"] == code
        for f in qc.FLAGS
    )

    passed = found == expected

    print(
        f"{'PASS' if passed else 'FAIL'} | "
        f"{name} | expected={expected} | "
        f"actual={found}"
    )

    return passed


results = []

# 1. Event khong khop nhan: ca sai
results.append(check_case(
    "01 - Eyes closed co frame open",
    make_frames(20),
    [make_event("eyes_closed", 0, 19)],
    "su_kien_vs_frame",
    True,
))

# 2. Event khop nhan: ca dung
results.append(check_case(
    "02 - Eyes closed hop le",
    make_frames(20, eye="closed"),
    [make_event("eyes_closed", 0, 19)],
    "su_kien_vs_frame",
    False,
))

# 3. Chuoi frame thieu event
results.append(check_case(
    "03 - Closed 16 frame thieu event",
    make_frames(16, eye="closed"),
    [],
    "frame_thieu_su_kien",
    True,
))

# 4. Chuoi frame co event
results.append(check_case(
    "04 - Closed co event day du",
    make_frames(16, eye="closed"),
    [make_event("eyes_closed", 0, 15)],
    "frame_thieu_su_kien",
    False,
))

# 5. Nhan sai tap gia tri
results.append(check_case(
    "05 - Nhan eye khong hop le",
    make_frames(10, eye="invalid"),
    [],
    "gia_tri_khong_hop_le",
    True,
))

# 6. Nhan hop le
results.append(check_case(
    "06 - Nhan nam trong GIA_TRI",
    make_frames(10),
    [],
    "gia_tri_khong_hop_le",
    False,
))

# 7. Event cung loai chong lan
results.append(check_case(
    "07 - Hai event yawn chong lan",
    make_frames(60, mouth="yawn"),
    [
        make_event("yawn", 0, 39),
        make_event("yawn", 20, 59),
    ],
    "chong_lan",
    True,
))

# 8. Event cung loai khong chong lan
results.append(check_case(
    "08 - Hai event yawn lien ke",
    make_frames(60, mouth="yawn"),
    [
        make_event("yawn", 0, 29),
        make_event("yawn", 30, 59),
    ],
    "chong_lan",
    False,
))

# 9. Ca bien: 15 frame chua du nguong
results.append(check_case(
    "09 - Closed 15 frame",
    make_frames(15, eye="closed"),
    [],
    "frame_thieu_su_kien",
    False,
))

# 10. Ca bien: event phu dung 50%
results.append(check_case(
    "10 - Event phu dung 50%",
    make_frames(32, eye="closed"),
    [make_event("eyes_closed", 0, 15)],
    "frame_thieu_su_kien",
    False,
))

print("\n=== SUMMARY ===")
print(f"PASS: {sum(results)}/{len(results)}")
print(f"FAIL: {len(results) - sum(results)}")

sys.exit(0 if all(results) else 1)
