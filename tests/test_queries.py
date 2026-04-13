# tests/test_queries.py

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
from core.models import VideoObject, Activity
from core.video_db import VideoDB


def build_test_db() -> VideoDB:
    """
    Tạo VideoDB mẫu dùng chung cho tất cả test.
    Video: dopeman_stakeout.mpg (90 frames)
    """
    db = VideoDB(order=4)

    # ── Objects ──────────────────────────────
    denis = VideoObject("Denis Dopeman", {"age": 56, "height": 186})
    denis.add_segment(10, 40)
    denis.add_segment(60, 90)

    jane = VideoObject("Jane Shady", {"age": 35, "height": 170})
    jane.add_segment(1, 50)
    jane.add_segment(70, 90)

    briefcase = VideoObject("briefcase", {"color": "black", "length": 40})
    briefcase.add_segment(1, 50)

    house = VideoObject("dopeman_house", {
        "address": "6717 Pimmit Drive",
        "type": "brick"
    })
    house.add_segment(1, 90)

    # ── Activities ───────────────────────────
    exchange = Activity("ExchangeObject", {
        "Giver"   : "Jane Shady",
        "Receiver": "Denis Dopeman",
        "Item"    : "briefcase"
    })
    exchange.add_segment(20, 40)

    seen = Activity("Seen", {"Subject": "Denis Dopeman"})
    seen.add_segment(10, 40)
    seen.add_segment(60, 90)

    db.add_video(
        vid_id     = "dopeman_stakeout.mpg",
        objects    = [denis, jane, briefcase, house],
        activities = [exchange, seen],
        framenum   = 90
    )

    # ── Second video ─────────────────────────
    maria = VideoObject("Maria", {"age": 28, "height": 165})
    maria.add_segment(0, 60)

    singing = Activity("Singing", {
        "Singer": "Maria",
        "Song"  : "You Are 16"
    })
    singing.add_segment(10, 50)

    db.add_video(
        vid_id     = "sound_of_music.mpg",
        objects    = [maria],
        activities = [singing],
        framenum   = 120
    )

    return db


# ─────────────────────────────────────────────


class TestFindVideoWithObject(unittest.TestCase):

    def setUp(self):
        self.db = build_test_db()

    def test_found_single_video(self):
        result = self.db.FindVideoWithObject("Denis Dopeman")
        self.assertGreater(len(result), 0)

    def test_correct_vid_id(self):
        result = self.db.FindVideoWithObject("Denis Dopeman")
        vid_ids = [r[0] for r in result]
        self.assertIn("dopeman_stakeout.mpg", vid_ids)

    def test_multiple_segments(self):
        """Denis có 2 segments → phải trả về 2 tuples."""
        result = self.db.FindVideoWithObject("Denis Dopeman")
        self.assertEqual(len(result), 2)

    def test_segment_values(self):
        result = self.db.FindVideoWithObject("Denis Dopeman")
        segments = [(s, e) for _, s, e in result]
        self.assertIn((10, 40), segments)
        self.assertIn((60, 90), segments)

    def test_not_found(self):
        result = self.db.FindVideoWithObject("Unknown Person")
        self.assertEqual(result, [])

    def test_object_in_second_video(self):
        result = self.db.FindVideoWithObject("Maria")
        vid_ids = [r[0] for r in result]
        self.assertIn("sound_of_music.mpg", vid_ids)

    def test_object_not_in_other_video(self):
        result = self.db.FindVideoWithObject("Denis Dopeman")
        vid_ids = [r[0] for r in result]
        self.assertNotIn("sound_of_music.mpg", vid_ids)


# ─────────────────────────────────────────────


class TestFindVideoWithActivity(unittest.TestCase):

    def setUp(self):
        self.db = build_test_db()

    def test_found(self):
        result = self.db.FindVideoWithActivity("ExchangeObject")
        self.assertGreater(len(result), 0)

    def test_correct_segment(self):
        result = self.db.FindVideoWithActivity("ExchangeObject")
        segments = [(s, e) for _, s, e in result]
        self.assertIn((20, 40), segments)

    def test_not_found(self):
        result = self.db.FindVideoWithActivity("Dancing")
        self.assertEqual(result, [])

    def test_activity_in_second_video(self):
        result = self.db.FindVideoWithActivity("Singing")
        vid_ids = [r[0] for r in result]
        self.assertIn("sound_of_music.mpg", vid_ids)

    def test_seen_multiple_segments(self):
        result = self.db.FindVideoWithActivity("Seen")
        self.assertEqual(len(result), 2)


# ─────────────────────────────────────────────


class TestFindVideoWithActivityandProp(unittest.TestCase):

    def setUp(self):
        self.db = build_test_db()

    def test_found_by_giver(self):
        result = self.db.FindVideoWithActivityandProp(
            "ExchangeObject", "Giver", "Jane Shady"
        )
        self.assertGreater(len(result), 0)

    def test_found_by_receiver(self):
        result = self.db.FindVideoWithActivityandProp(
            "ExchangeObject", "Receiver", "Denis Dopeman"
        )
        self.assertGreater(len(result), 0)

    def test_found_by_item(self):
        result = self.db.FindVideoWithActivityandProp(
            "ExchangeObject", "Item", "briefcase"
        )
        self.assertGreater(len(result), 0)

    def test_wrong_value(self):
        result = self.db.FindVideoWithActivityandProp(
            "ExchangeObject", "Giver", "Denis Dopeman"
        )
        self.assertEqual(result, [])

    def test_wrong_activity(self):
        result = self.db.FindVideoWithActivityandProp(
            "Dancing", "Singer", "Maria"
        )
        self.assertEqual(result, [])

    def test_second_video(self):
        result = self.db.FindVideoWithActivityandProp(
            "Singing", "Singer", "Maria"
        )
        vid_ids = [r[0] for r in result]
        self.assertIn("sound_of_music.mpg", vid_ids)


# ─────────────────────────────────────────────


class TestFindVideoWithObjectandProp(unittest.TestCase):

    def setUp(self):
        self.db = build_test_db()

    def test_found_by_age(self):
        result = self.db.FindVideoWithObjectandProp(
            "Denis Dopeman", "age", 56
        )
        self.assertGreater(len(result), 0)

    def test_found_by_height(self):
        result = self.db.FindVideoWithObjectandProp(
            "Jane Shady", "height", 170
        )
        self.assertGreater(len(result), 0)

    def test_found_by_color(self):
        result = self.db.FindVideoWithObjectandProp(
            "briefcase", "color", "black"
        )
        self.assertGreater(len(result), 0)

    def test_wrong_value(self):
        result = self.db.FindVideoWithObjectandProp(
            "Denis Dopeman", "age", 25
        )
        self.assertEqual(result, [])

    def test_wrong_prop(self):
        result = self.db.FindVideoWithObjectandProp(
            "Denis Dopeman", "weight", 80
        )
        self.assertEqual(result, [])

    def test_returns_all_segments(self):
        """Denis có 2 segments → cả 2 phải được trả về."""
        result = self.db.FindVideoWithObjectandProp(
            "Denis Dopeman", "age", 56
        )
        self.assertEqual(len(result), 2)


# ─────────────────────────────────────────────


class TestFindObjectsInVideo(unittest.TestCase):

    def setUp(self):
        self.db = build_test_db()
        self.vid = "dopeman_stakeout.mpg"

    def test_found_in_range(self):
        result = self.db.FindObjectsInVideo(self.vid, 1, 50)
        self.assertIn("Jane Shady", result)
        self.assertIn("briefcase", result)

    def test_house_always_present(self):
        """dopeman_house có segment [1,90) → xuất hiện ở mọi range."""
        for s, e in [(1, 30), (30, 60), (60, 90)]:
            result = self.db.FindObjectsInVideo(self.vid, s, e)
            self.assertIn("dopeman_house", result,
                          f"dopeman_house không có trong [{s},{e})")

    def test_denis_in_first_segment(self):
        result = self.db.FindObjectsInVideo(self.vid, 10, 40)
        self.assertIn("Denis Dopeman", result)

    def test_denis_in_second_segment(self):
        result = self.db.FindObjectsInVideo(self.vid, 60, 90)
        self.assertIn("Denis Dopeman", result)

    def test_briefcase_not_in_late_frames(self):
        """briefcase chỉ có [1,50) → không có ở [60,90)."""
        result = self.db.FindObjectsInVideo(self.vid, 60, 90)
        self.assertNotIn("briefcase", result)

    def test_video_not_found(self):
        result = self.db.FindObjectsInVideo("unknown.mpg", 1, 50)
        self.assertEqual(result, set())

    def test_returns_set(self):
        result = self.db.FindObjectsInVideo(self.vid, 1, 90)
        self.assertIsInstance(result, set)


# ─────────────────────────────────────────────


class TestFindActivitiesInVideo(unittest.TestCase):

    def setUp(self):
        self.db = build_test_db()
        self.vid = "dopeman_stakeout.mpg"

    def test_found_exchange(self):
        result = self.db.FindActivitiesInVideo(self.vid, 20, 40)
        self.assertIn("ExchangeObject", result)

    def test_found_seen(self):
        result = self.db.FindActivitiesInVideo(self.vid, 10, 40)
        self.assertIn("Seen", result)

    def test_not_found_outside_range(self):
        result = self.db.FindActivitiesInVideo(self.vid, 50, 55)
        self.assertNotIn("ExchangeObject", result)

    def test_returns_set(self):
        result = self.db.FindActivitiesInVideo(self.vid, 1, 90)
        self.assertIsInstance(result, set)

    def test_video_not_found(self):
        result = self.db.FindActivitiesInVideo("unknown.mpg", 1, 90)
        self.assertEqual(result, set())


# ─────────────────────────────────────────────


class TestFindActivitiesAndPropsinVideo(unittest.TestCase):

    def setUp(self):
        self.db = build_test_db()
        self.vid = "dopeman_stakeout.mpg"

    def test_returns_dict(self):
        result = self.db.FindActivitiesAndPropsinVideo(self.vid, 20, 40)
        self.assertIsInstance(result, dict)

    def test_exchange_props(self):
        result = self.db.FindActivitiesAndPropsinVideo(self.vid, 20, 40)
        self.assertIn("ExchangeObject", result)
        props = result["ExchangeObject"]
        self.assertEqual(props["Giver"], "Jane Shady")
        self.assertEqual(props["Receiver"], "Denis Dopeman")
        self.assertEqual(props["Item"], "briefcase")

    def test_empty_outside_range(self):
        result = self.db.FindActivitiesAndPropsinVideo(self.vid, 50, 55)
        self.assertNotIn("ExchangeObject", result)


# ─────────────────────────────────────────────


class TestFindObjectsAndPropsinVideo(unittest.TestCase):

    def setUp(self):
        self.db = build_test_db()
        self.vid = "dopeman_stakeout.mpg"

    def test_returns_dict(self):
        result = self.db.FindObjectsAndPropsinVideo(self.vid, 60, 90)
        self.assertIsInstance(result, dict)

    def test_denis_props(self):
        result = self.db.FindObjectsAndPropsinVideo(self.vid, 60, 90)
        self.assertIn("Denis Dopeman", result)
        props = result["Denis Dopeman"]
        self.assertEqual(props["age"], 56)
        self.assertEqual(props["height"], 186)

    def test_house_props(self):
        result = self.db.FindObjectsAndPropsinVideo(self.vid, 1, 90)
        self.assertIn("dopeman_house", result)
        props = result["dopeman_house"]
        self.assertEqual(props["type"], "brick")

    def test_briefcase_not_in_late_range(self):
        result = self.db.FindObjectsAndPropsinVideo(self.vid, 60, 90)
        self.assertNotIn("briefcase", result)

    def test_empty_video(self):
        result = self.db.FindObjectsAndPropsinVideo("unknown.mpg", 1, 90)
        self.assertEqual(result, {})


# ─────────────────────────────────────────────


if __name__ == "__main__":
    unittest.main(verbosity=2)