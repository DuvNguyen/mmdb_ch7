# tests/test_rtree.py

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
from core.models import Rectangle
from core.rtree import RSTree, RTreeNode


class TestRectangle(unittest.TestCase):
    """Test class Rectangle."""

    def test_area(self):
        r = Rectangle(0, 10, 0, 1)
        self.assertEqual(r.area(), 10)

    def test_area_zero_width(self):
        r = Rectangle(5, 15, 2, 2)
        # max(y2-y1, 1) = max(0, 1) = 1
        self.assertEqual(r.area(), 10)

    def test_intersects_overlap(self):
        r = Rectangle(10, 40, 0, 1)
        self.assertTrue(r.intersects(20, 50))

    def test_intersects_no_overlap(self):
        r = Rectangle(10, 40, 0, 1)
        self.assertFalse(r.intersects(50, 80))

    def test_intersects_adjacent(self):
        # [10,40) và [40,60) → không giao (chỉ chạm điểm)
        r = Rectangle(10, 40, 0, 1)
        self.assertFalse(r.intersects(40, 60))

    def test_intersects_contained(self):
        r = Rectangle(10, 50, 0, 1)
        self.assertTrue(r.intersects(20, 30))

    def test_contains(self):
        r1 = Rectangle(0, 100, 0, 5)
        r2 = Rectangle(10, 50, 1, 3)
        self.assertTrue(r1.contains(r2))
        self.assertFalse(r2.contains(r1))

    def test_expand_to_include(self):
        r1 = Rectangle(0, 30, 0, 1)
        r2 = Rectangle(20, 60, 1, 2)
        merged = r1.expand_to_include(r2)
        self.assertEqual(merged.x1, 0)
        self.assertEqual(merged.x2, 60)
        self.assertEqual(merged.y1, 0)
        self.assertEqual(merged.y2, 2)

    def test_expansion_needed(self):
        r1 = Rectangle(0, 30, 0, 1)   # area = 30
        r2 = Rectangle(20, 60, 0, 1)  # merged = [0,60) area=60
        self.assertEqual(r1.expansion_needed(r2), 30)

    def test_expansion_needed_contained(self):
        r1 = Rectangle(0, 100, 0, 1)
        r2 = Rectangle(10, 50, 0, 1)
        # r2 ⊆ r1 → không cần mở rộng
        self.assertEqual(r1.expansion_needed(r2), 0)


# ─────────────────────────────────────────────


class TestRTreeNode(unittest.TestCase):
    """Test class RTreeNode."""

    def test_is_full(self):
        node = RTreeNode(is_leaf=True, order=4)
        self.assertFalse(node.is_full())
        node.entries = [1, 2, 3, 4]
        self.assertTrue(node.is_full())

    def test_mbr_leaf(self):
        node = RTreeNode(is_leaf=True, order=4)
        node.entries = [
            Rectangle(10, 40, 0, 1),
            Rectangle(60, 90, 1, 2),
        ]
        mbr = node.mbr()
        self.assertEqual(mbr.x1, 10)
        self.assertEqual(mbr.x2, 90)
        self.assertEqual(mbr.y1, 0)
        self.assertEqual(mbr.y2, 2)

    def test_mbr_empty(self):
        node = RTreeNode(is_leaf=True, order=4)
        self.assertIsNone(node.mbr())


# ─────────────────────────────────────────────


class TestRSTree(unittest.TestCase):
    """Test class RSTree."""

    def setUp(self):
        """Tạo RS-Tree mẫu trước mỗi test."""
        self.tree = RSTree(order=4)
        # object1: [10,40) và [60,90)
        self.tree.insert_segment("Denis Dopeman", 10, 40)
        self.tree.insert_segment("Denis Dopeman", 60, 90)
        # object2: [1,50)
        self.tree.insert_segment("Jane Shady", 1, 50)
        # object3: [1,90)
        self.tree.insert_segment("dopeman_house", 1, 90)

    def test_insert_creates_index(self):
        """Sau khi insert, obj_index phải chứa obj_id."""
        self.assertIn("Denis Dopeman", self.tree.obj_index)
        self.assertIn("Jane Shady", self.tree.obj_index)
        self.assertIn("dopeman_house", self.tree.obj_index)

    def test_different_objects_different_y(self):
        """Mỗi object phải có y-index khác nhau."""
        y_values = list(self.tree.obj_index.values())
        self.assertEqual(len(y_values), len(set(y_values)))

    def test_search_finds_object_in_range(self):
        """Search [10,40) phải tìm được Denis Dopeman."""
        result = self.tree.search_range(10, 40)
        self.assertIn("Denis Dopeman", result)

    def test_search_finds_overlapping(self):
        """Search [1,50) phải tìm Jane Shady và Denis Dopeman."""
        result = self.tree.search_range(1, 50)
        self.assertIn("Jane Shady", result)
        self.assertIn("Denis Dopeman", result)

    def test_search_no_result(self):
        """Search ngoài range → không tìm thấy Denis."""
        result = self.tree.search_range(91, 100)
        self.assertNotIn("Denis Dopeman", result)

    def test_search_entire_range(self):
        """Search toàn bộ [1,90) → tìm thấy tất cả."""
        result = self.tree.search_range(1, 90)
        self.assertIn("Denis Dopeman", result)
        self.assertIn("Jane Shady", result)
        self.assertIn("dopeman_house", result)

    def test_house_appears_everywhere(self):
        """dopeman_house xuất hiện [1,90) → có ở mọi range con."""
        for s, e in [(1, 30), (30, 60), (60, 90)]:
            result = self.tree.search_range(s, e)
            self.assertIn("dopeman_house", result,
                          f"dopeman_house không tìm thấy trong [{s},{e})")

    def test_get_all_rectangles(self):
        """get_all_rectangles phải trả về đúng số lượng rect đã insert."""
        all_rects = self.tree.get_all_rectangles()
        # 2 + 1 + 1 = 4 rectangles
        self.assertEqual(len(all_rects), 4)

    def test_root_not_none(self):
        self.assertIsNotNone(self.tree.root)

    def test_insert_activity(self):
        """Insert activity với prefix ACT:"""
        self.tree.insert_segment("ACT:ExchangeObject", 20, 40)
        result = self.tree.search_range(20, 40)
        self.assertIn("ACT:ExchangeObject", result)

    def test_split_on_overflow(self):
        """Sau khi insert quá K items, cây phải split (root không còn là leaf)."""
        tree = RSTree(order=4)
        for i in range(6):
            tree.insert_segment(f"obj{i}", i * 10, i * 10 + 5)
        # Sau khi split, root phải là internal node
        self.assertFalse(tree.root.is_leaf)

    def test_get_tree_structure(self):
        """get_tree_structure phải trả về list không rỗng."""
        structure = self.tree.get_tree_structure()
        self.assertIsInstance(structure, list)
        self.assertGreater(len(structure), 0)

    def test_insert_same_object_multiple_segments(self):
        """Cùng một object, nhiều segment → search đều ra."""
        result_1 = self.tree.search_range(10, 40)
        result_2 = self.tree.search_range(60, 90)
        self.assertIn("Denis Dopeman", result_1)
        self.assertIn("Denis Dopeman", result_2)

    def test_search_boundary(self):
        """Test boundary: [40,60) không chứa Denis (gaps giữa 2 segment)."""
        result = self.tree.search_range(41, 59)
        self.assertNotIn("Denis Dopeman", result)


# ─────────────────────────────────────────────


class TestRSTreeOrder(unittest.TestCase):
    """Test RSTree với các order khác nhau."""

    def test_order_2(self):
        tree = RSTree(order=2)
        tree.insert_segment("A", 0, 10)
        tree.insert_segment("B", 10, 20)
        tree.insert_segment("C", 20, 30)
        result = tree.search_range(0, 30)
        self.assertIn("A", result)
        self.assertIn("B", result)
        self.assertIn("C", result)

    def test_order_8(self):
        tree = RSTree(order=8)
        for i in range(8):
            tree.insert_segment(f"obj{i}", i * 5, i * 5 + 4)
        result = tree.search_range(0, 40)
        for i in range(8):
            self.assertIn(f"obj{i}", result)

    def test_large_insert(self):
        """Insert 50 objects → search vẫn đúng."""
        tree = RSTree(order=4)
        for i in range(50):
            tree.insert_segment(f"obj{i}", i * 2, i * 2 + 1)
        result = tree.search_range(0, 100)
        self.assertEqual(len(result), 50)


# ─────────────────────────────────────────────


if __name__ == "__main__":
    unittest.main(verbosity=2)