# core/frame_segment_tree.py

import math


class FSTNode:
    """
    Một node trong Frame Segment Tree.
    Mỗi node đại diện cho một interval [lb, ub).
    """

    def __init__(self, lb, ub):
        self.lb = lb          # lower bound (frame start)
        self.ub = ub          # upper bound (frame end)
        self.objects = []     # list of obj_id xuất hiện TOÀN BỘ interval này
        self.lchild = None
        self.rchild = None

    def __repr__(self):
        return f"FSTNode([{self.lb},{self.ub}) objs={self.objects})"


# ─────────────────────────────────────────────


class FrameSegmentTree:
    """
    Frame Segment Tree theo Section 7 sách Multimedia Databases.

    Cách hoạt động:
      1. Thu thập tất cả endpoints của các segment → sort → tạo lá
      2. Xây cây nhị phân hoàn chỉnh từ các lá
      3. Với mỗi object, chèn segment vào cây:
         → node được đánh dấu nếu interval(node) ⊆ segment(object)
      4. OBJECTARRAY: obj_id -> list of node được đánh dấu
    """

    def __init__(self):
        self.root = None
        # obj_id -> list of FSTNode được đánh dấu
        self.OBJECTARRAY: dict[str, list] = {}
        # acid -> list of FSTNode được đánh dấu
        self.ACTIVITYARRAY: dict[str, list] = {}

    # ═══════════════════════════════════════════
    #  BUILD
    # ═══════════════════════════════════════════

    def build(self, objects: list, activities: list = None):
        """
        Xây dựng Frame Segment Tree từ danh sách objects và activities.

        Parameters:
            objects   : list of VideoObject
            activities: list of Activity
        """
        if activities is None:
            activities = []

        # Bước 1: Thu thập tất cả endpoints
        all_endpoints = set()
        for obj in objects:
            for (s, e) in obj.segments:
                all_endpoints.add(s)
                all_endpoints.add(e)
        for act in activities:
            for (s, e) in act.segments:
                all_endpoints.add(s)
                all_endpoints.add(e)

        if not all_endpoints:
            return

        # Bước 2: Xây cây
        self.root = self._build_tree(sorted(all_endpoints))

        # Bước 3: Chèn segments của từng object
        for obj in objects:
            self.OBJECTARRAY[obj.oid] = []
            for (s, e) in obj.segments:
                self._insert(self.root, s, e, obj.oid, self.OBJECTARRAY)

        # Bước 4: Chèn segments của từng activity
        for act in activities:
            self.ACTIVITYARRAY[act.acid] = []
            for (s, e) in act.segments:
                self._insert(self.root, s, e, act.acid, self.ACTIVITYARRAY)

    def _build_tree(self, points: list) -> FSTNode:
        """
        Xây cây từ danh sách endpoints đã sort.
        Padding lên lũy thừa của 2 nếu cần.
        """
        z = len(points)

        # Padding lên lũy thừa của 2
        r = max(1, math.ceil(math.log2(z))) if z > 1 else 1
        target = 2 ** r
        while len(points) < target + 1:
            points.append(points[-1] + 1)

        # Tạo lá: mỗi lá là interval [points[i], points[i+1])
        leaves = []
        for i in range(target):
            node = FSTNode(points[i], points[i + 1])
            leaves.append(node)

        # Gộp từng cặp lá thành node cha, từ dưới lên
        current_level = leaves
        while len(current_level) > 1:
            next_level = []
            for i in range(0, len(current_level), 2):
                left  = current_level[i]
                right = current_level[i + 1] if i + 1 < len(current_level) else None
                if right:
                    parent = FSTNode(left.lb, right.ub)
                    parent.lchild = left
                    parent.rchild = right
                else:
                    parent = left
                next_level.append(parent)
            current_level = next_level

        return current_level[0]  # root

    # ═══════════════════════════════════════════
    #  INSERT
    # ═══════════════════════════════════════════

    def _insert(self, node: FSTNode, seg_start: int, seg_end: int,
                item_id: str, array: dict):
        """
        Chèn item_id vào cây tại các node mà interval ⊆ [seg_start, seg_end).

        Quy tắc:
          - interval(node) ⊆ segment → đánh dấu node, dừng đệ quy
          - Không giao nhau          → bỏ qua
          - Giao một phần            → đệ quy xuống hai con
        """
        if node is None:
            return

        # Không giao nhau → bỏ qua
        if node.ub <= seg_start or node.lb >= seg_end:
            return

        # interval(node) ⊆ segment → đánh dấu node này
        if seg_start <= node.lb and node.ub <= seg_end:
            if item_id not in node.objects:
                node.objects.append(item_id)
            # Ghi nhận node này vào array
            if item_id in array:
                array[item_id].append(node)
            return

        # Giao một phần → đệ quy xuống hai con
        self._insert(node.lchild, seg_start, seg_end, item_id, array)
        self._insert(node.rchild, seg_start, seg_end, item_id, array)

    # ═══════════════════════════════════════════
    #  SEARCH  (Algorithm 7.1 trong sách)
    # ═══════════════════════════════════════════

    def find_objects_in_range(self, s: int, e: int) -> set:
        """
        Tìm tất cả obj_id xuất hiện trong đoạn [s, e).
        Cài đặt theo Algorithm 7.1 FindObjectsInVideo.

        Returns: set of obj_id
        """
        result = set()
        self._search(self.root, s, e, result)
        return result

    def _search(self, node: FSTNode, s: int, e: int, result: set):
        """
        Duyệt cây theo Algorithm 7.1:
          if [R.LB, R.UB) ⊆ [s,e) → lấy toàn bộ cây con (preorder)
          elif giao nhau           → lấy objects của node, đệ quy xuống con
        """
        if node is None:
            return

        # Không giao nhau → bỏ qua
        if node.ub <= s or node.lb >= e:
            return

        # interval(node) ⊆ [s, e) → preorder collect toàn bộ cây con
        if s <= node.lb and node.ub <= e:
            self._collect_all(node, result)
            return

        # Giao một phần → lấy objects của node hiện tại, đệ quy xuống con
        for item_id in node.objects:
            result.add(item_id)
        self._search(node.lchild, s, e, result)
        self._search(node.rchild, s, e, result)

    def _collect_all(self, node: FSTNode, result: set):
        """Thu thập tất cả item_id trong toàn bộ cây con (preorder)."""
        if node is None:
            return
        for item_id in node.objects:
            result.add(item_id)
        self._collect_all(node.lchild, result)
        self._collect_all(node.rchild, result)

    def find_activities_in_range(self, s: int, e: int) -> set:
        """
        Tìm tất cả acid xuất hiện trong đoạn [s, e).
        Tương tự find_objects_in_range nhưng duyệt ACTIVITYARRAY.
        """
        result = set()
        for acid, nodes in self.ACTIVITYARRAY.items():
            for node in nodes:
                if not (node.ub <= s or node.lb >= e):
                    result.add(acid)
                    break
        return result

    # ═══════════════════════════════════════════
    #  UTILITY
    # ═══════════════════════════════════════════

    def get_tree_structure(self) -> list:
        """
        Trả về cấu trúc cây dạng list of dict để visualize.
        """
        structure = []
        self._traverse(self.root, level=0, structure=structure)
        return structure

    def _traverse(self, node: FSTNode, level: int, structure: list):
        if node is None:
            return
        structure.append({
            "level": level,
            "lb": node.lb,
            "ub": node.ub,
            "objects": list(node.objects),
            "is_leaf": node.lchild is None and node.rchild is None
        })
        self._traverse(node.lchild, level + 1, structure)
        self._traverse(node.rchild, level + 1, structure)

    def print_tree(self, node: FSTNode = None, level: int = 0):
        """In cây ra console để debug."""
        if node is None:
            node = self.root
        if node is None:
            print("(empty tree)")
            return
        indent = "    " * level
        is_leaf = node.lchild is None and node.rchild is None
        tag = "[LEAF]" if is_leaf else "[NODE]"
        print(f"{indent}{tag} [{node.lb}, {node.ub})  objs={node.objects}")
        self._print_tree(node.lchild, level + 1)
        self._print_tree(node.rchild, level + 1)

    def _print_tree(self, node: FSTNode, level: int):
        if node is None:
            return
        indent = "    " * level
        is_leaf = node.lchild is None and node.rchild is None
        tag = "[LEAF]" if is_leaf else "[NODE]"
        print(f"{indent}{tag} [{node.lb}, {node.ub})  objs={node.objects}")
        self._print_tree(node.lchild, level + 1)
        self._print_tree(node.rchild, level + 1)