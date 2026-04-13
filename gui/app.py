# gui/app.py

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from core.video_db import VideoDB
from gui.query_panel import QueryPanel
from gui.tree_visualizer import TreeVisualizer


class App(tk.Tk):
    """
    Cửa sổ chính của ứng dụng RS-Tree Video Database.
    Layout:
      ┌─────────────────────────────────────────┐
      │  Toolbar: Load JSON | Select Video       │
      ├──────────────────┬──────────────────────┤
      │  QueryPanel      │  TreeVisualizer       │
      │  (8 hàm query)   │  (vẽ cây)            │
      └──────────────────┴──────────────────────┘
    """

    def __init__(self):
        super().__init__()
        self.title("RS-Tree Video Database")
        self.geometry("1200x700")
        self.resizable(True, True)
        self.configure(bg="#1e1e2e")

        # Database (Sử dụng order=2 để dễ minh họa việc Split)
        self.db = VideoDB(order=2)
        self.current_vid = tk.StringVar(value="")

        self._build_ui()

    # ═══════════════════════════════════════════
    #  BUILD UI
    # ═══════════════════════════════════════════

    def _build_ui(self):
        self._build_toolbar()
        self._build_main()
        self._build_statusbar()

    def _build_toolbar(self):
        toolbar = tk.Frame(self, bg="#313244", pady=6)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(
            toolbar, text="🎬  RS-Tree Video DB",
            bg="#313244", fg="#cdd6f4",
            font=("Helvetica", 13, "bold")
        ).pack(side=tk.LEFT, padx=12)

        # Load JSON button
        tk.Button(
            toolbar, text="📂  Load JSON",
            bg="#89b4fa", fg="#1e1e2e",
            font=("Helvetica", 10, "bold"),
            relief=tk.FLAT, padx=10, pady=4,
            cursor="hand2",
            command=self._load_json
        ).pack(side=tk.LEFT, padx=6)

        # Video selector
        tk.Label(
            toolbar, text="Video:",
            bg="#313244", fg="#a6e3a1",
            font=("Helvetica", 10)
        ).pack(side=tk.LEFT, padx=(20, 4))

        self.vid_combo = ttk.Combobox(
            toolbar,
            textvariable=self.current_vid,
            state="readonly", width=30,
            font=("Helvetica", 10)
        )
        self.vid_combo.pack(side=tk.LEFT, padx=4)
        self.vid_combo.bind("<<ComboboxSelected>>", self._on_video_change)

        # Show tree button
        tk.Button(
            toolbar, text="🌲  Show Tree",
            bg="#a6e3a1", fg="#1e1e2e",
            font=("Helvetica", 10, "bold"),
            relief=tk.FLAT, padx=10, pady=4,
            cursor="hand2",
            command=self._show_tree
        ).pack(side=tk.LEFT, padx=6)

        # Reset button
        tk.Button(
            toolbar, text="🔄  Reset Data",
            bg="#f38ba8", fg="#1e1e2e",
            font=("Helvetica", 10, "bold"),
            relief=tk.FLAT, padx=10, pady=4,
            cursor="hand2",
            command=self._reset_data
        ).pack(side=tk.RIGHT, padx=12)
        
        # Order label
        tk.Label(
            toolbar, text=f"Order: {self.db.order}",
            bg="#313244", fg="#fab387",
            font=("Helvetica", 10, "italic")
        ).pack(side=tk.RIGHT, padx=6)

    def _build_main(self):
        main = tk.PanedWindow(
            self, orient=tk.HORIZONTAL,
            bg="#1e1e2e", sashwidth=6,
            sashrelief=tk.RAISED
        )
        main.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # ── Left: Query Panel ─────────────────
        left_frame = tk.Frame(main, bg="#1e1e2e")
        self.query_panel = QueryPanel(left_frame, self.db, self.current_vid)
        self.query_panel.pack(fill=tk.BOTH, expand=True)
        main.add(left_frame, minsize=420)

        # ── Right: Tree Visualizer ────────────
        right_frame = tk.Frame(main, bg="#1e1e2e")
        self.tree_viz = TreeVisualizer(right_frame)
        self.tree_viz.pack(fill=tk.BOTH, expand=True)
        main.add(right_frame, minsize=400)

    def _build_statusbar(self):
        self.status_var = tk.StringVar(
            value="Chưa load dữ liệu. Nhấn 'Load JSON' để bắt đầu."
        )
        statusbar = tk.Label(
            self, textvariable=self.status_var,
            bg="#313244", fg="#a6adc8",
            font=("Helvetica", 9),
            anchor=tk.W, padx=10, pady=4
        )
        statusbar.pack(side=tk.BOTTOM, fill=tk.X)

    # ═══════════════════════════════════════════
    #  CALLBACKS
    # ═══════════════════════════════════════════

    def _load_json(self):
        """Mở file dialog, load JSON vào VideoDB."""
        filepath = filedialog.askopenfilename(
            title="Chọn file Segment Table JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not filepath:
            return
        try:
            self.db.load_from_json(filepath)
            videos = self.db.list_videos()
            self.vid_combo["values"] = videos
            if videos:
                self.current_vid.set(videos[0])
                self._on_video_change()
            self.status_var.set(
                f"✅ Loaded '{filepath}'  —  {len(videos)} video(s)"
            )
        except Exception as ex:
            messagebox.showerror("Lỗi load file", str(ex))
            self.status_var.set(f"❌ Lỗi: {ex}")

    def _on_video_change(self, event=None):
        """Khi user chọn video khác."""
        vid = self.current_vid.get()
        self.query_panel.set_video(vid)
        self.status_var.set(f"▶  Video hiện tại: {vid}")

    def _show_tree(self):
        """Vẽ RS-Tree của video hiện tại lên TreeVisualizer."""
        vid = self.current_vid.get()
        if not vid:
            messagebox.showwarning("Chưa chọn video", "Hãy load JSON hoặc tạo video mới.")
            return
        data = self.db.library.get(vid)
        if not data:
            return
        self.tree_viz.draw_rs_tree(data["rs_tree"], data["OBJECTARRAY"])
        self.status_var.set(f"🌲 Đang hiển thị RS-Tree của '{vid}' (Order={self.db.order})")

    def _reset_data(self):
        """Xóa sạch bộ nhớ để làm lại từ đầu."""
        if messagebox.askyesno("Reset", "Bạn có chắc muốn xóa toàn bộ dữ liệu hiện tại?"):
            self.db = VideoDB(order=2)
            self.current_vid.set("")
            self.vid_combo["values"] = []
            self.query_panel.db = self.db
            self.query_panel.set_video("")
            self.tree_viz.canvas_tree.delete("all")
            self.tree_viz.canvas_seg.delete("all")
            self.status_var.set("🔄 Đã reset toàn bộ dữ liệu. Order=2.")

    def refresh_viz(self):
        """Cho phép QueryPanel yêu cầu vẽ lại cây."""
        self._show_tree()


def run():
    app = App()
    app.mainloop()