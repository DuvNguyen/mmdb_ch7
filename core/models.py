# core/models.py


class Rectangle:
    """
    Hình chữ nhật đại diện cho một segment [x1, x2) của object ở dòng y.
    Trong RS-Tree: x = frame range, y = object index
    """

    def __init__(self, x1, x2, y1, y2, obj_id=None, is_real=True):
        self.x1 = x1          # frame start
        self.x2 = x2          # frame end
        self.y1 = y1          # object index start
        self.y2 = y2          # object index end
        self.obj_id = obj_id  # tên object (chỉ có ở real rectangle)
        self.is_real = is_real  # True = leaf rectangle, False = group MBR

    def area(self):
        return (self.x2 - self.x1) * max(self.y2 - self.y1, 1)

    def contains(self, other):
        """Kiểm tra self có chứa hoàn toàn other không."""
        return (
            self.x1 <= other.x1 and
            self.x2 >= other.x2 and
            self.y1 <= other.y1 and
            self.y2 >= other.y2
        )

    def intersects(self, x1, x2, y1=None, y2=None):
        """Kiểm tra có giao nhau với range [x1, x2) không."""
        x_overlap = not (self.x2 <= x1 or self.x1 >= x2)
        if y1 is None or y2 is None:
            return x_overlap
        y_overlap = not (self.y2 <= y1 or self.y1 >= y2)
        return x_overlap and y_overlap

    def expand_to_include(self, other):
        """Trả về MBR bao gồm cả self và other."""
        return Rectangle(
            min(self.x1, other.x1),
            max(self.x2, other.x2),
            min(self.y1, other.y1),
            max(self.y2, other.y2),
            is_real=False
        )

    def expansion_needed(self, other):
        """Diện tích cần mở rộng thêm để chứa other."""
        merged = self.expand_to_include(other)
        return merged.area() - self.area()

    def to_dict(self):
        return {
            "x1": self.x1, "x2": self.x2,
            "y1": self.y1, "y2": self.y2,
            "obj_id": self.obj_id,
            "is_real": self.is_real
        }

    def __repr__(self):
        return (
            f"Rect([{self.x1},{self.x2}) × [{self.y1},{self.y2}) "
            f"obj='{self.obj_id}')"
        )


# ─────────────────────────────────────────────


class VideoObject:
    """
    Một object xuất hiện trong video.
    Ví dụ: người, xe, vật thể...
    """

    def __init__(self, oid, fi_props=None):
        self.oid = oid                    # object id / tên
        self.fi_props = fi_props or {}    # frame-independent properties
        self.segments = []                # list of (start, end)

    def add_segment(self, s, e):
        """Thêm một đoạn frame [s, e) mà object này xuất hiện."""
        self.segments.append((s, e))

    def to_dict(self):
        return {
            "oid": self.oid,
            "fi_props": self.fi_props,
            "segments": self.segments
        }

    def __repr__(self):
        return f"VideoObject(oid='{self.oid}', segments={self.segments})"


# ─────────────────────────────────────────────


class Activity:
    """
    Một activity (hành động) xảy ra trong video.
    Ví dụ: ExchangeObject, Lecturing, Seen...
    """

    def __init__(self, acid, props=None):
        self.acid = acid          # activity id / tên
        self.props = props or {}  # properties: Giver, Receiver, Item...
        self.segments = []        # list of (start, end)

    def add_segment(self, s, e):
        """Thêm một đoạn frame [s, e) mà activity này xảy ra."""
        self.segments.append((s, e))

    def to_dict(self):
        return {
            "acid": self.acid,
            "props": self.props,
            "segments": self.segments
        }

    def __repr__(self):
        return (
            f"Activity(acid='{self.acid}', "
            f"props={self.props}, segments={self.segments})"
        )


# ─────────────────────────────────────────────


class VideoLibraryEntry:
    """
    Một entry trong video library.
    Chứa toàn bộ thông tin của một video.
    """

    def __init__(self, vid_id, framenum, objects=None, activities=None):
        self.vid_id = vid_id
        self.framenum = framenum
        self.objects = objects or []       # list of VideoObject
        self.activities = activities or [] # list of Activity

    def get_object(self, oid):
        for obj in self.objects:
            if obj.oid == oid:
                return obj
        return None

    def get_activity(self, acid):
        for act in self.activities:
            if act.acid == acid:
                return act
        return None

    def __repr__(self):
        return (
            f"VideoLibraryEntry(vid_id='{self.vid_id}', "
            f"framenum={self.framenum}, "
            f"objects={len(self.objects)}, "
            f"activities={len(self.activities)})"
        )