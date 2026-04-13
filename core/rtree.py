# core/rtree.py

import math


class RTreeNode:
    """
    Một node trong R-Tree.
    - Nếu là leaf : entries là list of Rectangle (real rectangles)
    - Nếu là internal: entries là list of (mbr, child_node)
    """

    def __init__(self, is_leaf=True, order=4):
        self.is_leaf = is_leaf
        self.order = order      # K: số rectangle tối đa mỗi node
        self.entries = []       # list[Rectangle] hoặc list[(Rectangle, RTreeNode)]

    def is_full(self):
        return len(self.entries) >= self.order

    def mbr(self):
        """Tính Minimum Bounding Rectangle của tất cả entries trong node."""
        if not self.entries:
            return None

        if self.is_leaf:
            rects = self.entries
        else:
            rects = [mbr for mbr, _ in self.entries]

        from core.models import Rectangle
        result = Rectangle(
            rects[0].x1, rects[0].x2,
            rects[0].y1, rects[0].y2,
            is_real=False
        )
        for r in rects[1:]:
            result = result.expand_to_include(r)
        return result

    def __repr__(self):
        return (
            f"RTreeNode(leaf={self.is_leaf}, "
            f"entries={len(self.entries)}/{self.order})"
        )


# ─────────────────────────────────────────────


class RSTree:
    """
    R-Segment Tree (RS-Tree) theo Section 4.5 sách Multimedia Databases.

    Ý tưởng:
      - Mỗi segment [s, e) của object_i được coi là một Rectangle:
            x: [s, e)      (frame range)
            y: [i, i+1)    (object index)
      - Dùng R-Tree để group các rectangles gần nhau lại.
      - Phù hợp cho disk-based storage: mỗi lần đọc đĩa
        lấy về K rectangles cùng lúc.
    """

    def __init__(self, order=4):
        self.order = order
        self.min_entries = math.ceil(order / 2)
        self.root = RTreeNode(is_leaf=True, order=order)

        # obj_id (str) -> y_index (int)
        self.obj_index: dict[str, int] = {}
        self.obj_counter = 0

    # ═══════════════════════════════════════════
    #  HELPER
    # ═══════════════════════════════════════════

    def _get_or_create_index(self, obj_id: str) -> int:
        """Lấy y-index của object, tạo mới nếu chưa có."""
        if obj_id not in self.obj_index:
            self.obj_index[obj_id] = self.obj_counter
            self.obj_counter += 1
        return self.obj_index[obj_id]

    def _find_parent(self, current: RTreeNode, target: RTreeNode):
        """Tìm node cha của target bằng cách duyệt cây."""
        if current.is_leaf:
            return None
        for mbr, child in current.entries:
            if child is target:
                return current
            result = self._find_parent(child, target)
            if result:
                return result
        return None

    def _update_mbr(self, node: RTreeNode):
        """Cập nhật lại MBR của tất cả entries trong node (internal node)."""
        if node.is_leaf:
            return
        updated = []
        for _, child in node.entries:
            updated.append((child.mbr(), child))
        node.entries = updated

    # ═══════════════════════════════════════════
    #  INSERT
    # ═══════════════════════════════════════════

    def insert_segment(self, obj_id: str, seg_start: int, seg_end: int):
        """
        Chèn segment [seg_start, seg_end) của obj_id vào RS-Tree.
        obj_id có thể là tên object hoặc "ACT:tên_activity".
        """
        from core.models import Rectangle
        y = self._get_or_create_index(obj_id)
        rect = Rectangle(
            x1=seg_start, x2=seg_end,
            y1=y, y2=y + 1,
            obj_id=obj_id,
            is_real=True
        )
        self._insert(self.root, rect)

    def _insert(self, node: RTreeNode, rect):
        """Đệ quy chèn rect vào cây."""
        if node.is_leaf:
            node.entries.append(rect)
            # Kiểm tra overflow
            if len(node.entries) > self.order:
                self._split_node(node)
        else:
            # Chọn node con cần mở rộng ít nhất
            best_child = self._choose_subtree(node, rect)
            self._insert(best_child, rect)
            # Cập nhật MBR sau khi chèn
            self._update_mbr(node)

    def _choose_subtree(self, node: RTreeNode, rect) -> RTreeNode:
        """
        Chọn node con cần mở rộng ít nhất để chứa rect.
        Tie-break: chọn node có diện tích MBR nhỏ hơn.
        """
        best_expansion = float('inf')
        best_area = float('inf')
        best_child = None

        for mbr, child in node.entries:
            expansion = mbr.expansion_needed(rect)
            area = mbr.area()
            if (expansion < best_expansion or
                    (expansion == best_expansion and area < best_area)):
                best_expansion = expansion
                best_area = area
                best_child = child

        return best_child

    def _split_node(self, node: RTreeNode):
        """
        Split node khi overflow (entries > order).
        Chiến lược: sắp xếp theo x1 rồi chia đôi.
        (Linear split - đơn giản, đủ dùng cho project này)
        """
        if node.is_leaf:
            sorted_entries = sorted(node.entries, key=lambda r: r.x1)
        else:
            sorted_entries = sorted(
                node.entries, key=lambda pair: pair[0].x1
            )

        mid = len(sorted_entries) // 2
        left_entries  = sorted_entries[:mid]
        right_entries = sorted_entries[mid:]

        # Node mới chứa nửa phải
        new_node = RTreeNode(is_leaf=node.is_leaf, order=self.order)
        new_node.entries = right_entries

        # Node cũ giữ nửa trái
        node.entries = left_entries

        if node is self.root:
            # Tạo root mới
            from core.models import Rectangle
            new_root = RTreeNode(is_leaf=False, order=self.order)
            new_root.entries = [
                (node.mbr(),     node),
                (new_node.mbr(), new_node),
            ]
            self.root = new_root
        else:
            self._propagate_split(node, new_node)

    def _propagate_split(self, old_node: RTreeNode, new_node: RTreeNode):
        """Sau khi split, cập nhật node cha."""
        parent = self._find_parent(self.root, old_node)
        if parent is None:
            return

        # Cập nhật MBR của old_node trong parent
        for i, (mbr, child) in enumerate(parent.entries):
            if child is old_node:
                parent.entries[i] = (old_node.mbr(), old_node)
                break

        # Thêm new_node vào parent
        parent.entries.append((new_node.mbr(), new_node))

        # Nếu parent overflow → split tiếp
        if len(parent.entries) > self.order:
            self._split_node(parent)

    # ═══════════════════════════════════════════
    #  SEARCH
    # ═══════════════════════════════════════════

    def search_range(self, x1: int, x2: int,
                     y1: int = None, y2: int = None) -> set:
        """
        Tìm tất cả obj_id có segment giao với [x1, x2).
        Nếu cung cấp y1, y2 → lọc thêm theo object index.

        Returns: set of obj_id (str)
        """
        results = set()
        self._search(self.root, x1, x2, y1, y2, results)
        return results

    def _search(self, node: RTreeNode,
                x1, x2, y1, y2, results: set):
        """Duyệt đệ quy tìm các rectangle giao với range."""
        if node is None:
            return

        if node.is_leaf:
            for rect in node.entries:
                if rect.intersects(x1, x2, y1, y2):
                    results.add(rect.obj_id)
        else:
            for mbr, child in node.entries:
                # Chỉ đi xuống nếu MBR giao với range
                if mbr.intersects(x1, x2, y1, y2):
                    self._search(child, x1, x2, y1, y2, results)

    # ═══════════════════════════════════════════
    #  UTILITY
    # ═══════════════════════════════════════════

    def get_all_rectangles(self) -> list:
        """Trả về tất cả real rectangles trong cây (dùng để visualize)."""
        rects = []
        self._collect_rects(self.root, rects)
        return rects

    def _collect_rects(self, node: RTreeNode, rects: list):
        if node is None:
            return
        if node.is_leaf:
            rects.extend(node.entries)
        else:
            for _, child in node.entries:
                self._collect_rects(child, rects)

    def get_tree_structure(self) -> list:
        """
        Trả về cấu trúc cây dạng list of dict để visualize.
        Mỗi phần tử: { level, mbr, is_leaf, num_entries }
        """
        structure = []
        self._traverse(self.root, level=0, structure=structure)
        return structure

    def _traverse(self, node: RTreeNode, level: int, structure: list):
        if node is None:
            return
        mbr = node.mbr()
        structure.append({
            "level": level,
            "is_leaf": node.is_leaf,
            "num_entries": len(node.entries),
            "mbr": mbr.to_dict() if mbr else None
        })
        if not node.is_leaf:
            for _, child in node.entries:
                self._traverse(child, level + 1, structure)

    def print_tree(self, node: RTreeNode = None, level: int = 0):
        """In cây ra console để debug."""
        if node is None:
            node = self.root
        indent = "    " * level
        mbr = node.mbr()
        if node.is_leaf:
            print(f"{indent}[LEAF] {len(node.entries)} entries")
            for rect in node.entries:
                print(f"{indent}  └─ {rect}")
        else:
            print(f"{indent}[NODE] MBR={mbr}  ({len(node.entries)} children)")
            for _, child in node.entries:
                self.print_tree(child, level + 1)