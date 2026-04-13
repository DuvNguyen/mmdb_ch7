# tests/test_demo_90frames.py

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
from core.models import VideoObject, Activity
from core.video_db import VideoDB


def build_90frame_db() -> tuple[VideoDB, str]:
    """
    Tạo video demo 90 frames theo yêu cầu phần (d).
    Mô phỏng video giám sát sân bay.

    Objects:
      - Denis Dopeman   : [10,40), [60,90)
      - Jane Shady      : [1,50),  [70,90)
      - briefcase       : [1,50)
      - dopeman_house   : [1,90)
      - ford_taurus     : [5,35)
      - cessna_plane    : [55,90)

    Activities:
      - ExchangeObject  : [20,40)
      - Seen            : [10,40), [60,90)
      - CarOnRunway     : [5,35)
      - PlaneLanding    : [55,75)
    """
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
        "Vehicle"      : "ford_taurus",
        "Color"        : "black",
        "LicensePlate" : "VA-ZZK7152"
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


# ─────────────────────────────────────────────


class TestDemo90Frames(unittest.TestCase):
    """
    Test toàn bộ hệ thống trên video 90 frames.
    Kiểm tra tất cả 8 hàm query.
    """

    def setUp(self):
        self.db, self.vid = build_90frame_db()

    # ── Setup sanity ─────────────────────────

    def test_video_loaded(self):
        self.assertIn(self.vid, self.db.list_videos())

    def test_framenum(self):
        entry = self.db.library[self.vid]["entry"]
        self.assertEqual(entry.framenum, 90)

    def test_object_count(self):
        entry = self.db.library[self.vid]["entry"]
        self.assertEqual(len(entry.objects), 6)

    def test_activity_count(self):
        entry = self.db.library[self.vid]["entry"]
        self.assertEqual(len(entry.activities), 4)

    # ── Hàm 1: FindVideoWithObject ───────────

    def test_F1_denis_found(self):
        r = self.db.FindVideoWithObject("Denis Dopeman")
        self.assertEqual(len(r), 2)

    def test_F1_cessna_found(self):
        r = self.db.FindVideoWithObject("cessna_plane")
        segs = [(s, e) for _, s, e in r]
        self.assertIn((55, 90), segs)

    def test_F1_ford_found(self):
        r = self.db.FindVideoWithObject("ford_taurus")
        segs = [(s, e) for _, s, e in r]
        self.assertIn((5, 35), segs)

    def test_F1_not_found(self):
        r = self.db.FindVideoWithObject("ghost")
        self.assertEqual(r, [])

    # ── Hàm 2: FindVideoWithActivity ─────────

    def test_F2_exchange_found(self):
        r = self.db.FindVideoWithActivity("ExchangeObject")
        segs = [(s, e) for _, s, e in r]
        self.assertIn((20, 40), segs)

    def test_F2_plane_landing_found(self):
        r = self.db.FindVideoWithActivity("PlaneLanding")
        segs = [(s, e) for _, s, e in r]
        self.assertIn((55, 75), segs)

    def test_F2_not_found(self):
        r = self.db.FindVideoWithActivity("Dancing")
        self.assertEqual(r, [])

    # ── Hàm 3: FindVideoWithActivityandProp ──

    def test_F3_exchange_giver(self):
        r = self.db.FindVideoWithActivityandProp(
            "ExchangeObject", "Giver", "Jane Shady"
        )
        self.assertGreater(len(r), 0)

    def test_F3_plane_marking(self):
        r = self.db.FindVideoWithActivityandProp(
            "PlaneLanding", "Marking", "zz8016"
        )
        self.assertGreater(len(r), 0)

    def test_F3_car_license(self):
        r = self.db.FindVideoWithActivityandProp(
            "CarOnRunway", "LicensePlate", "VA-ZZK7152"
        )
        self.assertGreater(len(r), 0)

    def test_F3_wrong_value(self):
        r = self.db.FindVideoWithActivityandProp(
            "ExchangeObject", "Giver", "Denis Dopeman"
        )
        self.assertEqual(r, [])

    # ── Hàm 4: FindVideoWithObjectandProp ────

    def test_F4_ford_color(self):
        r = self.db.FindVideoWithObjectandProp(
            "ford_taurus", "color", "black"
        )
        self.assertGreater(len(r), 0)

    def test_F4_cessna_frequency(self):
        r = self.db.FindVideoWithObjectandProp(
            "cessna_plane", "frequency", "150KHz"
        )
        self.assertGreater(len(r), 0)

    def test_F4_wrong_prop_value(self):
        r = self.db.FindVideoWithObjectandProp(
            "ford_taurus", "color", "red"
        )
        self.assertEqual(r, [])

    # ── Hàm 5: FindObjectsInVideo ────────────

    def test_F5_early_frames(self):
        """Frame 1-35: phải có Denis, Jane, briefcase, house, ford."""
        r = self.db.FindObjectsInVideo(self.vid, 1, 35)
        self.assertIn("Denis Dopeman",  r)
        self.assertIn("Jane Shady",     r)
        self.assertIn("briefcase",      r)
        self.assertIn("dopeman_house",  r)
        self.assertIn("ford_taurus",    r)

    def test_F5_late_frames(self):
        """Frame 60-90: phải có Denis, Jane, house, cessna."""
        r = self.db.FindObjectsInVideo(self.vid, 60, 90)
        self.assertIn("Denis Dopeman",  r)
        self.assertIn("Jane Shady",     r)
        self.assertIn("dopeman_house",  r)
        self.assertIn("cessna_plane",   r)

    def test_F5_briefcase_not_late(self):
        """briefcase [1,50) → không có ở frame 60-90."""
        r = self.db.FindObjectsInVideo(self.vid, 60, 90)
        self.assertNotIn("briefcase", r)

    def test_F5_ford_not_late(self):
        """ford_taurus [5,35) → không có ở frame 60-90."""
        r = self.db.FindObjectsInVideo(self.vid, 60, 90)
        self.assertNotIn("ford_taurus", r)

    def test_F5_full_range(self):
        """Full range [1,90): phải có tất cả objects."""
        r = self.db.FindObjectsInVideo(self.vid, 1, 90)
        for obj in ["Denis Dopeman", "Jane Shady",
                    "briefcase", "dopeman_house",
                    "ford_taurus", "cessna_plane"]:
            self.assertIn(obj, r)

    # ── Hàm 6: FindActivitiesInVideo ─────────

    def test_F6_exchange_in_range(self):
        r = self.db.FindActivitiesInVideo(self.vid, 20, 40)
        self.assertIn("ExchangeObject", r)

    def test_F6_car_in_range(self):
        r = self.db.FindActivitiesInVideo(self.vid, 5, 35)
        self.assertIn("CarOnRunway", r)

    def test_F6_plane_in_range(self):
        r = self.db.FindActivitiesInVideo(self.vid, 55, 75)
        self.assertIn("PlaneLanding", r)

    def test_F6_exchange_not_in_late(self):
        r = self.db.FindActivitiesInVideo(self.vid, 60, 90)
        self.assertNotIn("ExchangeObject", r)

    # ── Hàm 7: FindActivitiesAndPropsinVideo ─

    def test_F7_returns_dict(self):
        r = self.db.FindActivitiesAndPropsinVideo(self.vid, 20, 40)
        self.assertIsInstance(r, dict)

    def test_F7_exchange_props(self):
        r = self.db.FindActivitiesAndPropsinVideo(self.vid, 20, 40)
        self.assertIn("ExchangeObject", r)
        self.assertEqual(r["ExchangeObject"]["Item"], "briefcase")

    def test_F7_car_props(self):
        r = self.db.FindActivitiesAndPropsinVideo(self.vid, 5, 35)
        self.assertIn("CarOnRunway", r)
        self.assertEqual(
            r["CarOnRunway"]["LicensePlate"], "VA-ZZK7152"
        )

    def test_F7_plane_props(self):
        r = self.db.FindActivitiesAndPropsinVideo(self.vid, 55, 75)
        self.assertIn("PlaneLanding", r)
        self.assertEqual(r["PlaneLanding"]["Marking"], "zz8016")

    # ── Hàm 8: FindObjectsAndPropsinVideo ────

    def test_F8_returns_dict(self):
        r = self.db.FindObjectsAndPropsinVideo(self.vid, 60, 90)
        self.assertIsInstance(r, dict)

    def test_F8_denis_props(self):
        r = self.db.FindObjectsAndPropsinVideo(self.vid, 60, 90)
        self.assertIn("Denis Dopeman", r)
        self.assertEqual(r["Denis Dopeman"]["age"],    56)
        self.assertEqual(r["Denis Dopeman"]["height"], 186)

    def test_F8_ford_props(self):
        r = self.db.FindObjectsAndPropsinVideo(self.vid, 5, 35)
        self.assertIn("ford_taurus", r)
        self.assertEqual(r["ford_taurus"]["license_plate"], "VA-ZZK7152")

    def test_F8_cessna_props(self):
        r = self.db.FindObjectsAndPropsinVideo(self.vid, 55, 90)
        self.assertIn("cessna_plane", r)
        self.assertEqual(r["cessna_plane"]["marking"], "zz8016")

    def test_F8_house_always_present(self):
        for s, e in [(1, 30), (30, 60), (60, 90)]:
            r = self.db.FindObjectsAndPropsinVideo(self.vid, s, e)
            self.assertIn("dopeman_house", r,
                          f"dopeman_house không có trong [{s},{e})")


# ─────────────────────────────────────────────


class TestDemo90FramesPrintReport(unittest.TestCase):
    """
    In báo cáo demo ra console.
    Dùng để minh họa phần (d) của đề bài.
    """

    def test_print_full_report(self):
        db, vid = build_90frame_db()

        SEP = "=" * 60

        print(f"\n{SEP}")
        print("DEMO: RS-Tree Video Database — 90 frames")
        print(f"Video: {vid}")
        print(SEP)

        entry = db.library[vid]["entry"]
        print(f"  Frames    : {entry.framenum}")
        print(f"  Objects   : {[o.oid for o in entry.objects]}")
        print(f"  Activities: {[a.acid for a in entry.activities]}")

        tests = [
            ("F1 FindVideoWithObject('Denis Dopeman')",
             lambda: db.FindVideoWithObject("Denis Dopeman")),

            ("F2 FindVideoWithActivity('PlaneLanding')",
             lambda: db.FindVideoWithActivity("PlaneLanding")),

            ("F3 FindVideoWithActivityandProp('ExchangeObject','Giver','Jane Shady')",
             lambda: db.FindVideoWithActivityandProp(
                 "ExchangeObject", "Giver", "Jane Shady")),

            ("F4 FindVideoWithObjectandProp('ford_taurus','color','black')",
             lambda: db.FindVideoWithObjectandProp(
                 "ford_taurus", "color", "black")),

            ("F5 FindObjectsInVideo(vid, 1, 50)",
             lambda: db.FindObjectsInVideo(vid, 1, 50)),

            ("F6 FindActivitiesInVideo(vid, 20, 40)",
             lambda: db.FindActivitiesInVideo(vid, 20, 40)),

            ("F7 FindActivitiesAndPropsinVideo(vid, 5, 35)",
             lambda: db.FindActivitiesAndPropsinVideo(vid, 5, 35)),

            ("F8 FindObjectsAndPropsinVideo(vid, 60, 90)",
             lambda: db.FindObjectsAndPropsinVideo(vid, 60, 90)),
        ]

        for name, func in tests:
            print(f"\n{'─'*55}")
            print(f"  {name}")
            print(f"{'─'*55}")
            result = func()
            if isinstance(result, dict):
                for k, v in result.items():
                    print(f"    {k}: {v}")
            elif isinstance(result, set):
                for item in sorted(result):
                    print(f"    • {item}")
            elif isinstance(result, list):
                for item in result:
                    print(f"    • {item}")
            else:
                print(f"    {result}")

        print(f"\n{SEP}")
        print("DEMO HOÀN TẤT")
        print(SEP)

        # Test luôn pass vì chỉ để in
        self.assertTrue(True)


# ─────────────────────────────────────────────


if __name__ == "__main__":
    unittest.main(verbosity=2)