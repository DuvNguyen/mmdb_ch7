# gui/tree_visualizer.py

import tkinter as tk
from tkinter import ttk
from core.rtree import RSTree, RTreeNode


class TreeVisualizer(tk.Frame):
    """
    Panel bên phải — vẽ RS-Tree lên Canvas.

    Layout:
      ┌─────────────────────────────┐
      │  Tabs: [RS-Tree] [Segments] │
      ├─────────────────────────────┤
      │  Canvas (vẽ cây / segments) │
      │  Scrollbar X + Y            │
      └─────────────────────────────┘
    """

    # Màu sắc
    COLOR_BG        = "#1e1e2e"
    COLOR_NODE      = "#313244"
    COLOR_LEAF      = "#45475a"
    COLOR_MBR       = "#89b4fa"
    COLOR_RECT      = "#a6e3a1"
    COLOR_LINE      = "#585b70"
    COLOR_TEXT      = "#cdd6f4"
    COLOR_TEXT_LEAF = "#f9e2af"

    # Kích thước node
    NODE_W  = 120
    NODE_H  = 40
    H_GAP   = 20
    V_GAP   = 70

    def __init__(self, master):
        super().__init__(master, bg=self.COLOR_BG)
        self.node_info_map = {}  # canvas_id -> full_text_to_show
        self.current_popup = None
        self._build_ui()

    # ═══════════════════════════════════════════
    #  BUILD UI
    # ═══════════════════════════════════════════

    def _build_ui(self):
        tk.Label(
            self, text="Tree Visualizer",
            bg=self.COLOR_BG, fg="#cdd6f4",
            font=("Helvetica", 12, "bold")
        ).pack(anchor=tk.W, padx=12, pady=(10, 4))

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=8)

        # ── Tabs ─────────────────────────────
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # Tab 1: RS-Tree
        tab_tree = tk.Frame(self.notebook, bg=self.COLOR_BG)
        self.notebook.add(tab_tree, text="  🌲 RS-Tree  ")
        self.canvas_tree = self._make_canvas(tab_tree)

        # Tab 2: Segments
        tab_seg = tk.Frame(self.notebook, bg=self.COLOR_BG)
        self.notebook.add(tab_seg, text="  📊 Segments  ")
        self.canvas_seg = self._make_canvas(tab_seg)

        # Chú thích
        self._build_legend()

    def _make_canvas(self, parent) -> tk.Canvas:
        """Tạo canvas có scrollbar X và Y."""
        frame = tk.Frame(parent, bg=self.COLOR_BG)
        frame.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(
            frame,
            bg=self.COLOR_BG,
            highlightthickness=0,
            scrollregion=(0, 0, 2000, 1500)
        )

        sb_y = tk.Scrollbar(frame, orient=tk.VERTICAL,
                            command=canvas.yview)
        sb_x = tk.Scrollbar(parent, orient=tk.HORIZONTAL,
                             command=canvas.xview)

        canvas.configure(
            yscrollcommand=sb_y.set,
            xscrollcommand=sb_x.set
        )

        sb_y.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb_x.pack(side=tk.BOTTOM, fill=tk.X)

        # Click để xem chi tiết
        canvas.bind("<Button-1>", self._on_canvas_click)
        
        return canvas

    def _build_legend(self):
        leg = tk.Frame(self, bg="#313244", pady=4)
        leg.pack(fill=tk.X, padx=6, pady=(0, 4))

        items = [
            (self.COLOR_MBR,  "Internal node (MBR)"),
            (self.COLOR_RECT, "Leaf node (real rect)"),
            (self.COLOR_LINE, "Edge"),
        ]
        for color, label in items:
            tk.Canvas(
                leg, width=14, height=14,
                bg=color, highlightthickness=0
            ).pack(side=tk.LEFT, padx=(8, 2))
            tk.Label(
                leg, text=label,
                bg="#313244", fg="#a6adc8",
                font=("Helvetica", 9)
            ).pack(side=tk.LEFT, padx=(0, 12))

    # ═══════════════════════════════════════════
    #  DRAW RS-TREE
    # ═══════════════════════════════════════════

    def draw_rs_tree(self, rs_tree: RSTree, obj_array: dict):
        """
        Vẽ RS-Tree lên Tab 1 và Segment chart lên Tab 2.
        """
        self.canvas_tree.delete("all")
        self.canvas_seg.delete("all")
        self.node_info_map.clear()

        if rs_tree.root is None:
            self._draw_text_center(self.canvas_tree, "Cây rỗng")
            return

        # ── Tính vị trí các node ─────────────
        positions = {}
        self._calc_positions(rs_tree.root, positions, x=0, y=0, level=0)

        # Chuẩn hóa tọa độ (shift về 0)
        if positions:
            min_x = min(x for x, y in positions.values())
            positions = {
                node: (x - min_x + 60, y + 40)
                for node, (x, y) in positions.items()
            }

        # Cập nhật scroll region
        if positions:
            max_x = max(x for x, y in positions.values()) + self.NODE_W + 60
            max_y = max(y for x, y in positions.values()) + self.NODE_H + 60
            self.canvas_tree.configure(
                scrollregion=(0, 0, max(max_x, 800), max(max_y, 600))
            )

        # ── Vẽ edges trước ───────────────────
        self._draw_edges(rs_tree.root, positions)

        # ── Vẽ nodes ─────────────────────────
        self._draw_nodes(rs_tree.root, positions)

        # ── Vẽ segment chart ─────────────────
        self._draw_segment_chart(rs_tree, obj_array)

    def _calc_positions(self, node: RTreeNode, positions: dict,
                        x: int, y: int, level: int) -> int:
        """
        Tính tọa độ (x, y) của mỗi node bằng cách
        duyệt cây và gán x theo thứ tự in-order.
        Trả về x tiếp theo có thể dùng.
        """
        if node is None:
            return x

        if node.is_leaf:
            positions[id(node)] = (x * (self.NODE_W + self.H_GAP),
                                   level * (self.NODE_H + self.V_GAP))
            return x + 1
        else:
            children = [child for _, child in node.entries]
            start_x = x
            child_xs = []
            for child in children:
                x = self._calc_positions(child, positions, x, level + 1, level + 1)
                child_xs.append(x - 1)

            # Node cha nằm giữa các con
            if child_xs:
                center_x = (start_x + x - 1) / 2
            else:
                center_x = x
                x += 1

            positions[id(node)] = (center_x * (self.NODE_W + self.H_GAP),
                                   level * (self.NODE_H + self.V_GAP))
            return x

    def _draw_edges(self, node: RTreeNode, positions: dict):
        """Vẽ đường nối từ node cha xuống các con."""
        if node is None or node.is_leaf:
            return

        px, py = positions.get(id(node), (0, 0))
        pcx = px + self.NODE_W // 2
        pcy = py + self.NODE_H

        for _, child in node.entries:
            cx, cy = positions.get(id(child), (0, 0))
            ccx = cx + self.NODE_W // 2
            ccy = cy

            self.canvas_tree.create_line(
                pcx, pcy, ccx, ccy,
                fill=self.COLOR_LINE,
                width=1.5,
                smooth=True
            )
            self._draw_edges(child, positions)

    def _draw_nodes(self, node: RTreeNode, positions: dict):
        """Vẽ từng node lên canvas."""
        if node is None:
            return

        x, y = positions.get(id(node), (0, 0))
        mbr = node.mbr()

        if node.is_leaf:
            color  = self.COLOR_LEAF
            border = self.COLOR_RECT
            # Lấy tên objects trong leaf
            labels = [r.obj_id or "?" for r in node.entries]
            label  = ", ".join(
                (s[:10] + "…" if len(s) > 10 else s) for s in labels
            )
            info = f"[{mbr.x1},{mbr.x2})" if mbr else ""
        else:
            color  = self.COLOR_NODE
            border = self.COLOR_MBR
            label  = f"MBR [{mbr.x1},{mbr.x2})" if mbr else "MBR"
            info   = f"{len(node.entries)} children"

        # Vẽ hình chữ nhật node
        rect_id = self.canvas_tree.create_rectangle(
            x, y,
            x + self.NODE_W, y + self.NODE_H,
            fill=color, outline=border, width=2,
            tags=("node_box",)
        )

        # Label chính
        text_id1 = self.canvas_tree.create_text(
            x + self.NODE_W // 2, y + 12,
            text=label,
            fill=self.COLOR_TEXT_LEAF if node.is_leaf else self.COLOR_MBR,
            font=("Courier", 8, "bold"),
            width=self.NODE_W - 6,
            tags=("node_text",)
        )

        # Info phụ
        text_id2 = self.canvas_tree.create_text(
            x + self.NODE_W // 2, y + 28,
            text=info,
            fill="#a6adc8",
            font=("Courier", 8),
            width=self.NODE_W - 6,
            tags=("node_text",)
        )

        # Lưu dữ liệu để hiện popup
        full_info = f"--- NODE DETAILS ---\n"
        full_info += f"Type: {'Leaf' if node.is_leaf else 'Internal'}\n"
        if mbr:
            full_info += f"Time Range (Frames): [{mbr.x1}, {mbr.x2})\n"
            full_info += f"Object Index Range: [{mbr.y1}, {mbr.y2})\n"
        
        if node.is_leaf:
            full_info += f"\nContents (Real Rectangles):\n"
            for r in node.entries:
                full_info += f" - {r.obj_id}: Frame[{r.x1},{r.x2})\n"
        else:
            full_info += f"\nNumber of Children: {len(node.entries)}\n"

        self.node_info_map[rect_id] = full_info
        self.node_info_map[text_id1] = full_info
        self.node_info_map[text_id2] = full_info

        # Đệ quy xuống con
        if not node.is_leaf:
            for _, child in node.entries:
                self._draw_nodes(child, positions)

    def _on_canvas_click(self, event):
        """Xử lý khi người dùng click vào một node trên canvas."""
        canvas = event.widget
        item = canvas.find_closest(canvas.canvasx(event.x), canvas.canvasy(event.y))
        
        if item and item[0] in self.node_info_map:
            content = self.node_info_map[item[0]]
            self._show_detail_popup(content)

    def _show_detail_popup(self, content):
        # Nếu đang có popup mở, đóng nó trước khi mở cái mới
        if self.current_popup is not None:
            try:
                self.current_popup.destroy()
            except:
                pass
        
        popup = tk.Toplevel(self)
        self.current_popup = popup
        popup.title("Chi tiết Node / Segment")
        popup.geometry("400x300")
        popup.configure(bg=self.COLOR_BG)
        
        txt = tk.Text(popup, bg="#313244", fg="#cdd6f4", font=("Consolas", 10), padx=10, pady=10)
        txt.pack(fill=tk.BOTH, expand=True)
        txt.insert(tk.END, content)
        txt.configure(state=tk.DISABLED)

    # ═══════════════════════════════════════════
    #  DRAW SEGMENT CHART
    # ═══════════════════════════════════════════

    def _draw_segment_chart(self, rs_tree: RSTree, obj_array: dict):
        """
        Vẽ biểu đồ segment (giống hình trong slide bài giảng):
          y-axis: tên objects
          x-axis: frame number
          bar   : segment [s, e) của từng object
        """
        canvas = self.canvas_seg
        canvas.delete("all")

        rects = rs_tree.get_all_rectangles()
        if not rects:
            self._draw_text_center(canvas, "Không có dữ liệu")
            return

        # ── Tính scale ───────────────────────
        MARGIN_LEFT  = 180
        MARGIN_TOP   = 50
        MARGIN_BOTTOM = 40
        BAR_H        = 22
        ROW_H        = 44
        SCALE_X      = 8.0   # Tăng tỉ lệ x (8 pixel per frame) để nhìn rõ hơn

        # Danh sách objects (không tính ACT:)
        obj_ids = sorted(set(
            r.obj_id for r in rects
            if r.obj_id and not r.obj_id.startswith("ACT:")
        ))
        act_ids = sorted(set(
            r.obj_id[4:] for r in rects
            if r.obj_id and r.obj_id.startswith("ACT:")
        ))
        all_ids = obj_ids + ["── activities ──"] + act_ids if act_ids else obj_ids

        max_frame = max(r.x2 for r in rects)
        chart_w   = int(max_frame * SCALE_X) + MARGIN_LEFT + 40
        chart_h   = len(all_ids) * ROW_H + MARGIN_TOP + MARGIN_BOTTOM + 20

        canvas.configure(scrollregion=(0, 0, chart_w, chart_h))

        # ── Vẽ grid dọc và thước đo khung hình ──────────────────
        step = 5 # Hiện mỗi 5 khung hình
        for f in range(0, max_frame + 1, step):
            gx = MARGIN_LEFT + int(f * SCALE_X)
            # Đường kẻ mờ
            canvas.create_line(
                gx, MARGIN_TOP - 5,
                gx, MARGIN_TOP + len(all_ids) * ROW_H,
                fill="#313244" if f % 10 != 0 else "#45475a", 
                dash=(2, 4)
            )
            # Số frame ở phía TRÊN
            canvas.create_text(
                gx, MARGIN_TOP - 20,
                text=str(f),
                fill="#89b4fa" if f % 10 == 0 else "#585b70",
                font=("Courier", 8, "bold" if f % 10 == 0 else "normal")
            )
            # Số frame ở phía DƯỚI
            canvas.create_text(
                gx, MARGIN_TOP + len(all_ids) * ROW_H + 15,
                text=str(f),
                fill="#585b70",
                font=("Courier", 8)
            )

        # ── Vẽ từng row ──────────────────────
        colors = [
            "#89b4fa", "#a6e3a1", "#fab387",
            "#f38ba8", "#cba6f7", "#94e2d5",
            "#f9e2af", "#eba0ac"
        ]

        for row_idx, oid in enumerate(all_ids):
            ry = MARGIN_TOP + row_idx * ROW_H

            # Separator label
            if oid == "── activities ──":
                canvas.create_line(
                    0, ry + ROW_H // 2,
                    chart_w, ry + ROW_H // 2,
                    fill="#585b70", dash=(4, 4)
                )
                canvas.create_text(
                    MARGIN_LEFT // 2, ry + ROW_H // 2,
                    text="activities",
                    fill="#585b70",
                    font=("Courier", 8, "italic")
                )
                continue

            color = colors[row_idx % len(colors)]

            # Tên object / activity (y-axis label)
            display_name = oid if len(oid) <= 16 else oid[:14] + "…"
            canvas.create_text(
                MARGIN_LEFT - 6, ry + ROW_H // 2,
                text=display_name,
                fill=color,
                font=("Courier", 9, "bold"),
                anchor=tk.E
            )

            # Đường ngang cơ sở
            canvas.create_line(
                MARGIN_LEFT, ry + ROW_H // 2,
                MARGIN_LEFT + int(max_frame * SCALE_X), ry + ROW_H // 2,
                fill="#313244"
            )

            # Lấy segments của object này
            is_act = oid in act_ids
            prefix = "ACT:" if is_act else ""
            segs = [
                r for r in rects
                if r.obj_id == prefix + oid
            ]

            for seg in segs:
                bx1 = MARGIN_LEFT + int(seg.x1 * SCALE_X)
                bx2 = MARGIN_LEFT + int(seg.x2 * SCALE_X)
                by1 = ry + (ROW_H - BAR_H) // 2
                by2 = by1 + BAR_H

                # Bar
                bar_id = canvas.create_rectangle(
                    bx1, by1, bx2, by2,
                    fill=color, outline="#1e1e2e",
                    width=1,
                    tags=("segment_bar",)
                )

                # Lưu data cho segment bar
                seg_info = f"--- SEGMENT DETAILS ---\n"
                seg_info += f"Object/Activity: {oid}\n"
                seg_info += f"Start Frame: {seg.x1}\n"
                seg_info += f"End Frame: {seg.x2}\n"
                seg_info += f"Duration: {seg.x2 - seg.x1} frames\n"
                if not is_act:
                    seg_info += f"\nProperties: {seg.obj_id}\n"
                
                self.node_info_map[bar_id] = seg_info

                # Label frame range trong bar (nếu đủ rộng)
                bar_width = bx2 - bx1
                if bar_width > 40:
                    canvas.create_text(
                        (bx1 + bx2) // 2, (by1 + by2) // 2,
                        text=f"{seg.x1}–{seg.x2}",
                        fill="#1e1e2e",
                        font=("Courier", 8, "bold")
                    )

        # ── X-axis label ─────────────────────
        canvas.create_text(
            MARGIN_LEFT + int(max_frame * SCALE_X) // 2,
            MARGIN_TOP + len(all_ids) * ROW_H + 16,
            text="Frame number →",
            fill="#a6adc8",
            font=("Courier", 9)
        )

    # ═══════════════════════════════════════════
    #  UTILITY
    # ═══════════════════════════════════════════

    def _draw_text_center(self, canvas: tk.Canvas, text: str):
        canvas.create_text(
            400, 300,
            text=text,
            fill="#585b70",
            font=("Helvetica", 14)
        )