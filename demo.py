# demo.py
# Chạy demo phần (d) — không cần GUI

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from core.models import VideoObject, Activity
from core.video_db import VideoDB


# ═══════════════════════════════════════════
#  BUILD DATABASE
# ═══════════════════════════════════════════

def build_demo_db() -> tuple[VideoDB, str]:
    db  = VideoDB(order=4)
    VID = "dopeman_stakeout_90f.mpg"

    # ── Objects ──────────────────────────────
    denis = VideoObject("Denis Dopeman", {
        "age": 56, "height": 186, "shirtcolor": "grey"
    })
    denis.add_segment(10, 40)
    denis.add_segment(60, 90)

    jane = VideoObject("Jane Shady", {
        "age": 35, "height": 170, "shirtcolor": "blue"
    })
    jane.add_segment(1, 50)
    jane.add_segment(70, 90)

    briefcase = VideoObject("briefcase", {
        "color": "black", "length": 40, "width": 31
    })
    briefcase.add_segment(1, 50)

    house = VideoObject("dopeman_house", {
        "address": "6717 Pimmit Drive",
        "type"   : "brick",
        "color"  : "brown"
    })
    house.add_segment(1, 90)

    ford = VideoObject("ford_taurus", {
        "color"        : "black",
        "license_plate": "VA-ZZK7152",
        "make"         : "ford"
    })
    ford.add_segment(5, 35)

    cessna = VideoObject("cessna_plane", {
        "marking"  : "zz8016",
        "frequency": "150KHz",
        "type"     : "cessna"
    })
    cessna.add_segment(55, 90)

    # ── Activities ───────────────────────────
    exchange = Activity("ExchangeObject", {
        "Giver"   : "Jane Shady",
        "Receiver": "Denis Dopeman",
        "Item"    : "briefcase"
    })
    exchange.add_segment(20, 40)

    seen = Activity("Seen", {
        "Subject": "Denis Dopeman"
    })
    seen.add_segment(10, 40)
    seen.add_segment(60, 90)

    car_on_runway = Activity("CarOnRunway", {
        "Vehicle"     : "ford_taurus",
        "Color"       : "black",
        "LicensePlate": "VA-ZZK7152"
    })
    car_on_runway.add_segment(5, 35)

    plane_landing = Activity("PlaneLanding", {
        "Plane"    : "cessna_plane",
        "Marking"  : "zz8016",
        "Frequency": "150KHz"
    })
    plane_landing.add_segment(55, 75)

    db.add_video(
        vid_id     = VID,
        objects    = [denis, jane, briefcase, house, ford, cessna],
        activities = [exchange, seen, car_on_runway, plane_landing],
        framenum   = 90
    )

    return db, VID


# ═══════════════════════════════════════════
#  PRINT HELPERS
# ═══════════════════════════════════════════

SEP  = "=" * 60
SEP2 = "─" * 60


def header(title: str):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)


def section(title: str):
    print(f"\n{SEP2}")
    print(f"  {title}")
    print(SEP2)


def print_result(result):
    if isinstance(result, dict):
        if not result:
            print("    (không có kết quả)")
            return
        for k, v in result.items():
            print(f"    ▸ {k}")
            if isinstance(v, dict):
                for pk, pv in v.items():
                    print(f"        {pk:18s}: {pv}")
            else:
                print(f"        {v}")

    elif isinstance(result, set):
        if not result:
            print("    (không có kết quả)")
            return
        for item in sorted(result):
            print(f"    • {item}")

    elif isinstance(result, list):
        if not result:
            print("    (không có kết quả)")
            return
        for item in result:
            if isinstance(item, tuple):
                vid_id, s, e = item
                print(f"    • Video  : {vid_id}")
                print(f"      Segment: [{s}, {e})")
            else:
                print(f"    • {item}")
    else:
        print(f"    {result}")


# ═══════════════════════════════════════════
#  DEMO SECTIONS
# ═══════════════════════════════════════════

def demo_video_info(db: VideoDB, vid: str):
    header("THÔNG TIN VIDEO")
    entry = db.library[vid]["entry"]
    print(f"  Video ID  : {vid}")
    print(f"  Frames    : {entry.framenum}")
    print(f"\n  Objects ({len(entry.objects)}):")
    for obj in entry.objects:
        print(f"    • {obj.oid:20s} segments={obj.segments}")
        for k, v in obj.fi_props.items():
            print(f"      {k:18s}: {v}")
    print(f"\n  Activities ({len(entry.activities)}):")
    for act in entry.activities:
        print(f"    • {act.acid:20s} segments={act.segments}")
        for k, v in act.props.items():
            print(f"      {k:18s}: {v}")


def demo_trees(db: VideoDB, vid: str):
    header("CẤU TRÚC CÂY")

    section("Frame Segment Tree")
    db.print_fst(vid)

    section("RS-Tree")
    db.print_rs_tree(vid)


def demo_8_queries(db: VideoDB, vid: str):
    header("8 HÀM QUERY")

    # ── F1 ───────────────────────────────────
    section("F1: FindVideoWithObject('Denis Dopeman')")
    print_result(db.FindVideoWithObject("Denis Dopeman"))

    section("F1: FindVideoWithObject('cessna_plane')")
    print_result(db.FindVideoWithObject("cessna_plane"))

    # ── F2 ───────────────────────────────────
    section("F2: FindVideoWithActivity('PlaneLanding')")
    print_result(db.FindVideoWithActivity("PlaneLanding"))

    section("F2: FindVideoWithActivity('CarOnRunway')")
    print_result(db.FindVideoWithActivity("CarOnRunway"))

    # ── F3 ───────────────────────────────────
    section("F3: FindVideoWithActivityandProp"
            "('ExchangeObject','Giver','Jane Shady')")
    print_result(db.FindVideoWithActivityandProp(
        "ExchangeObject", "Giver", "Jane Shady"
    ))

    section("F3: FindVideoWithActivityandProp"
            "('PlaneLanding','Marking','zz8016')")
    print_result(db.FindVideoWithActivityandProp(
        "PlaneLanding", "Marking", "zz8016"
    ))

    # ── F4 ───────────────────────────────────
    section("F4: FindVideoWithObjectandProp"
            "('ford_taurus','color','black')")
    print_result(db.FindVideoWithObjectandProp(
        "ford_taurus", "color", "black"
    ))

    section("F4: FindVideoWithObjectandProp"
            "('cessna_plane','frequency','150KHz')")
    print_result(db.FindVideoWithObjectandProp(
        "cessna_plane", "frequency", "150KHz"
    ))

    # ── F5 ───────────────────────────────────
    section("F5: FindObjectsInVideo(vid, s=1, e=50)")
    print_result(db.FindObjectsInVideo(vid, 1, 50))

    section("F5: FindObjectsInVideo(vid, s=60, e=90)")
    print_result(db.FindObjectsInVideo(vid, 60, 90))

    # ── F6 ───────────────────────────────────
    section("F6: FindActivitiesInVideo(vid, s=20, e=40)")
    print_result(db.FindActivitiesInVideo(vid, 20, 40))

    section("F6: FindActivitiesInVideo(vid, s=55, e=75)")
    print_result(db.FindActivitiesInVideo(vid, 55, 75))

    # ── F7 ───────────────────────────────────
    section("F7: FindActivitiesAndPropsinVideo(vid, s=5, e=35)")
    print_result(db.FindActivitiesAndPropsinVideo(vid, 5, 35))

    section("F7: FindActivitiesAndPropsinVideo(vid, s=20, e=40)")
    print_result(db.FindActivitiesAndPropsinVideo(vid, 20, 40))

    # ── F8 ───────────────────────────────────
    section("F8: FindObjectsAndPropsinVideo(vid, s=60, e=90)")
    print_result(db.FindObjectsAndPropsinVideo(vid, 60, 90))

    section("F8: FindObjectsAndPropsinVideo(vid, s=5, e=35)")
    print_result(db.FindObjectsAndPropsinVideo(vid, 5, 35))


def demo_frame_by_frame(db: VideoDB, vid: str):
    """
    Minh họa phần (d): cho thấy cách cây truy cập
    từng đoạn frame của video 90 frames.
    """
    header("MINH HỌA TRUY CẬP TỪNG ĐOẠN FRAME (phần d)")

    checkpoints = [
        (1,  10,  "Trước khi Denis xuất hiện"),
        (10, 20,  "Denis vừa xuất hiện"),
        (20, 40,  "Giao dịch briefcase"),
        (40, 55,  "Denis rời đi, máy bay chuẩn bị"),
        (55, 75,  "Máy bay hạ cánh"),
        (60, 90,  "Denis quay lại + máy bay"),
        (70, 90,  "Giai đoạn cuối"),
    ]

    for s, e, desc in checkpoints:
        print(f"\n  📌 Frame [{s:2d} → {e:2d}]  —  {desc}")

        objs = db.FindObjectsInVideo(vid, s, e)
        acts = db.FindActivitiesInVideo(vid, s, e)

        print(f"     Objects   : {', '.join(sorted(objs)) if objs else '(none)'}")
        print(f"     Activities: {', '.join(sorted(acts)) if acts else '(none)'}")


# ═══════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════

def main():
    print(SEP)
    print("  RS-Tree Video Database — DEMO")
    print("  INT1418 Multimedia Database Systems")
    print(SEP)

    db, vid = build_demo_db()

    demo_video_info(db, vid)
    demo_trees(db, vid)
    demo_8_queries(db, vid)
    demo_frame_by_frame(db, vid)

    print(f"\n{SEP}")
    print("  DEMO HOÀN TẤT")
    print(SEP)


if __name__ == "__main__":
    main()