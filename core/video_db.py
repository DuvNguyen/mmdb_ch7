# core/video_db.py

import json
from core.models import VideoObject, Activity, VideoLibraryEntry
from core.rtree import RSTree
from core.frame_segment_tree import FrameSegmentTree


class VideoDB:
    """
    Video Library Database dùng RS-Tree để index.

    Cung cấp đầy đủ 8 hàm query theo sách:
      1. FindVideoWithObject(o)
      2. FindVideoWithActivity(a)
      3. FindVideoWithActivityandProp(a, p, z)
      4. FindVideoWithObjectandProp(o, p, z)
      5. FindObjectsInVideo(v, s, e)
      6. FindActivitiesInVideo(v, s, e)
      7. FindActivitiesAndPropsinVideo(v, s, e)
      8. FindObjectsAndPropsinVideo(v, s, e)
    """

    def __init__(self, order: int = 4):
        self.order = order
        # vid_id -> {
        #   'entry'         : VideoLibraryEntry,
        #   'rs_tree'       : RSTree,
        #   'fst'           : FrameSegmentTree,
        #   'OBJECTARRAY'   : dict[oid, VideoObject],
        #   'ACTIVITYARRAY' : dict[acid, Activity],
        # }
        self.library: dict = {}

    # ═══════════════════════════════════════════
    #  LOAD
    # ═══════════════════════════════════════════

    def load_from_json(self, filepath: str):
        """
        Đọc segment table từ file JSON và xây dựng RS-Tree + FST.

        JSON format:
        {
          "videos": [
            {
              "vid_id"    : "...",
              "framenum"  : 90,
              "objects"   : [ { "oid": "...", "fi_props": {}, "segments": [[s,e],...] } ],
              "activities": [ { "acid": "...", "props": {}, "segments": [[s,e],...] } ]
            }
          ]
        }
        """
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        for vid_data in data.get("videos", []):
            objects    = []
            activities = []

            for o in vid_data.get("objects", []):
                obj = VideoObject(o["oid"], o.get("fi_props", {}))
                for seg in o.get("segments", []):
                    obj.add_segment(seg[0], seg[1])
                objects.append(obj)

            for a in vid_data.get("activities", []):
                act = Activity(a["acid"], a.get("props", {}))
                for seg in a.get("segments", []):
                    act.add_segment(seg[0], seg[1])
                activities.append(act)

            self.add_video(
                vid_id     = vid_data["vid_id"],
                objects    = objects,
                activities = activities,
                framenum   = vid_data["framenum"]
            )

        print(f"[VideoDB] Loaded {len(self.library)} video(s) from '{filepath}'")

    def add_video(self, vid_id: str, objects: list,
                  activities: list, framenum: int):
        """
        Thêm một video vào library.
        Tự động xây dựng RS-Tree và Frame Segment Tree.
        """
        # ── RS-Tree ──────────────────────────────
        rs_tree = RSTree(order=self.order)
        for obj in objects:
            for (s, e) in obj.segments:
                rs_tree.insert_segment(obj.oid, s, e)
        for act in activities:
            for (s, e) in act.segments:
                rs_tree.insert_segment("ACT:" + act.acid, s, e)

        # ── Frame Segment Tree ───────────────────
        fst = FrameSegmentTree()
        fst.build(objects, activities)

        # ── OBJECTARRAY / ACTIVITYARRAY ──────────
        obj_dict = {obj.oid:  obj for obj in objects}
        act_dict = {act.acid: act for act in activities}

        # ── VideoLibraryEntry ────────────────────
        entry = VideoLibraryEntry(vid_id, framenum, objects, activities)

        self.library[vid_id] = {
            "entry"         : entry,
            "rs_tree"       : rs_tree,
            "fst"           : fst,
            "OBJECTARRAY"   : obj_dict,
            "ACTIVITYARRAY" : act_dict,
        }
        print(f"[VideoDB] Added video '{vid_id}' "
              f"({len(objects)} objects, {len(activities)} activities, "
              f"{framenum} frames)")

    # ═══════════════════════════════════════════
    #  HELPER
    # ═══════════════════════════════════════════

    def _get_data(self, vid_id: str) -> dict | None:
        data = self.library.get(vid_id)
        if data is None:
            print(f"[VideoDB] WARNING: video '{vid_id}' not found.")
        return data

    def list_videos(self) -> list:
        """Trả về danh sách tất cả vid_id trong library."""
        return list(self.library.keys())

    # ═══════════════════════════════════════════
    #  8 HÀM QUERY
    # ═══════════════════════════════════════════

    # ── 1 ───────────────────────────────────────
    def FindVideoWithObject(self, obj_name: str) -> list:
        """
        Tìm tất cả (vid_id, start_frame, end_frame)
        có chứa object obj_name trong toàn bộ đoạn [start, end].

        SELECT VIDEO_ID FROM INTOBJECTARRAY WHERE OBJ = o
        """
        results = []
        for vid_id, data in self.library.items():
            obj = data["OBJECTARRAY"].get(obj_name)
            if obj:
                for (s, e) in obj.segments:
                    results.append((vid_id, s, e))
        return results

    # ── 2 ───────────────────────────────────────
    def FindVideoWithActivity(self, activity_name: str) -> list:
        """
        Tìm tất cả (vid_id, start_frame, end_frame)
        có chứa activity activity_name.

        SELECT VIDEO_ID FROM INTACTIVITYARRAY WHERE ACT = a
        """
        results = []
        for vid_id, data in self.library.items():
            act = data["ACTIVITYARRAY"].get(activity_name)
            if act:
                for (s, e) in act.segments:
                    results.append((vid_id, s, e))
        return results

    # ── 3 ───────────────────────────────────────
    def FindVideoWithActivityandProp(self, activity_name: str,
                                     prop: str, value) -> list:
        """
        Tìm tất cả (vid_id, s, e) có activity với property p = value.

        SELECT VIDEO_ID FROM INTACTIVITYARRAY t
        WHERE ACT = a AND t.p = z
        """
        results = []
        for vid_id, data in self.library.items():
            act = data["ACTIVITYARRAY"].get(activity_name)
            if act and act.props.get(prop) == value:
                for (s, e) in act.segments:
                    results.append((vid_id, s, e))
        return results

    # ── 4 ───────────────────────────────────────
    def FindVideoWithObjectandProp(self, obj_name: str,
                                   prop: str, value) -> list:
        """
        Tìm tất cả (vid_id, s, e) có object với property p = value.

        SELECT VIDEO_ID FROM INTOBJECTARRAY t
        WHERE OBJ = o AND t.p = z
        """
        results = []
        for vid_id, data in self.library.items():
            obj = data["OBJECTARRAY"].get(obj_name)
            if obj and obj.fi_props.get(prop) == value:
                for (s, e) in obj.segments:
                    results.append((vid_id, s, e))
        return results

    # ── 5 ───────────────────────────────────────
    def FindObjectsInVideo(self, vid_id: str,
                           s: int, e: int) -> set:
        """
        Tìm tất cả objects xuất hiện trong [s, e) của video vid_id.
        Dùng Frame Segment Tree (Algorithm 7.1).
        """
        data = self._get_data(vid_id)
        if not data:
            return set()
        fst: FrameSegmentTree = data["fst"]
        return fst.find_objects_in_range(s, e)

    # ── 6 ───────────────────────────────────────
    def FindActivitiesInVideo(self, vid_id: str,
                              s: int, e: int) -> set:
        """
        Tìm tất cả activities xảy ra trong [s, e) của video vid_id.
        """
        data = self._get_data(vid_id)
        if not data:
            return set()
        fst: FrameSegmentTree = data["fst"]
        return fst.find_activities_in_range(s, e)

    # ── 7 ───────────────────────────────────────
    def FindActivitiesAndPropsinVideo(self, vid_id: str,
                                      s: int, e: int) -> dict:
        """
        Trả về dict:
          { acid: { prop1: val1, prop2: val2, ... }, ... }
        cho tất cả activities xảy ra trong [s, e).
        """
        data = self._get_data(vid_id)
        if not data:
            return {}
        acids = self.FindActivitiesInVideo(vid_id, s, e)
        result = {}
        for acid in acids:
            act = data["ACTIVITYARRAY"].get(acid)
            if act:
                result[acid] = act.props
        return result

    # ── 8 ───────────────────────────────────────
    def FindObjectsAndPropsinVideo(self, vid_id: str,
                                   s: int, e: int) -> dict:
        """
        Trả về dict:
          { oid: { prop1: val1, prop2: val2, ... }, ... }
        cho tất cả objects xuất hiện trong [s, e).
        """
        data = self._get_data(vid_id)
        if not data:
            return {}
        oids = self.FindObjectsInVideo(vid_id, s, e)
        result = {}
        for oid in oids:
            obj = data["OBJECTARRAY"].get(oid)
            if obj:
                result[oid] = obj.fi_props
        return result

    # ═══════════════════════════════════════════
    #  DEBUG
    # ═══════════════════════════════════════════

    def print_rs_tree(self, vid_id: str):
        """In RS-Tree của video ra console."""
        data = self._get_data(vid_id)
        if data:
            print(f"\n── RS-Tree of '{vid_id}' ──")
            data["rs_tree"].print_tree()

    def print_fst(self, vid_id: str):
        """In Frame Segment Tree của video ra console."""
        data = self._get_data(vid_id)
        if data:
            print(f"\n── Frame Segment Tree of '{vid_id}' ──")
            data["fst"].print_tree()