# gui/query_panel.py

import tkinter as tk
from tkinter import ttk
from core.video_db import VideoDB


class QueryPanel(tk.Frame):
    """
    Panel bên trái chứa 8 hàm query.
    Layout:
      ┌─────────────────────────────┐
      │  Chọn hàm query (Combobox)  │
      │  Form nhập tham số động     │
      │  Nút [Run Query]            │
      │  Kết quả (Text box)         │
      └─────────────────────────────┘
    """

    QUERIES = [
        "1. FindVideoWithObject(o)",
        "2. FindVideoWithActivity(a)",
        "3. FindVideoWithActivityandProp(a, p, z)",
        "4. FindVideoWithObjectandProp(o, p, z)",
        "5. FindObjectsInVideo(v, s, e)",
        "6. FindActivitiesInVideo(v, s, e)",
        "7. FindActivitiesAndPropsinVideo(v, s, e)",
        "8. FindObjectsAndPropsinVideo(v, s, e)",
    ]

    def __init__(self, master, db: VideoDB, current_vid: tk.StringVar):
        super().__init__(master, bg="#1e1e2e")
        self.db = db
        self.current_vid = current_vid

        # Các biến input động
        self.var_o   = tk.StringVar()   # object name
        self.var_a   = tk.StringVar()   # activity name
        self.var_p   = tk.StringVar()   # property name
        self.var_z   = tk.StringVar()   # property value
        self.var_s   = tk.StringVar()   # start frame
        self.var_e   = tk.StringVar()   # end frame

        # Biến cho Manual Insert
        self.ins_vid = tk.StringVar(value="demo_video")
        self.ins_obj = tk.StringVar(value="ObjA")
        self.ins_s   = tk.StringVar(value="10")
        self.ins_e   = tk.StringVar(value="30")

        self._build_ui()

    # ═══════════════════════════════════════════
    #  BUILD UI
    # ═══════════════════════════════════════════

    def _build_ui(self):
        # ── Title ────────────────────────────
        tk.Label(
            self, text="Query Panel",
            bg="#1e1e2e", fg="#cdd6f4",
            font=("Helvetica", 12, "bold")
        ).pack(anchor=tk.W, padx=12, pady=(10, 4))

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=8)

        # ── Query selector ────────────────────
        sel_frame = tk.Frame(self, bg="#1e1e2e")
        sel_frame.pack(fill=tk.X, padx=12, pady=8)

        tk.Label(
            sel_frame, text="Chọn hàm query:",
            bg="#1e1e2e", fg="#a6adc8",
            font=("Helvetica", 10)
        ).pack(anchor=tk.W)

        self.query_combo = ttk.Combobox(
            sel_frame,
            values=self.QUERIES,
            state="readonly",
            font=("Helvetica", 10),
            width=42
        )
        self.query_combo.current(0)
        self.query_combo.pack(fill=tk.X, pady=4)
        self.query_combo.bind("<<ComboboxSelected>>", self._on_query_change)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=8)

        # ── Form tham số ─────────────────────
        self.form_frame = tk.Frame(self, bg="#1e1e2e")
        self.form_frame.pack(fill=tk.X, padx=12, pady=8)

        self._build_form()

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=8)

        # ── Run button ────────────────────────
        tk.Button(
            self,
            text="▶  Run Query",
            bg="#89b4fa", fg="#1e1e2e",
            font=("Helvetica", 11, "bold"),
            relief=tk.FLAT, padx=14, pady=6,
            cursor="hand2",
            command=self._run_query
        ).pack(padx=12, pady=10, anchor=tk.W)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=8)

        # ── Kết quả ───────────────────────────
        tk.Label(
            self, text="Kết quả:",
            bg="#1e1e2e", fg="#a6adc8",
            font=("Helvetica", 10)
        ).pack(anchor=tk.W, padx=12, pady=(8, 2))

        result_frame = tk.Frame(self, bg="#1e1e2e")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 10))

        scrollbar = tk.Scrollbar(result_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.result_text = tk.Text(
            result_frame,
            bg="#181825", fg="#cdd6f4",
            font=("Courier", 10),
            relief=tk.FLAT,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            state=tk.DISABLED
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.result_text.yview)

        # Màu sắc cho kết quả
        self.result_text.tag_config("header",  foreground="#89b4fa")
        self.result_text.tag_config("success", foreground="#a6e3a1")
        self.result_text.tag_config("warning", foreground="#f9e2af")
        self.result_text.tag_config("error",   foreground="#f38ba8")
        self.result_text.tag_config("key",     foreground="#cba6f7")
        self.result_text.tag_config("value",   foreground="#fab387")

        # Hiển thị form đúng với query đầu tiên
        self._on_query_change()

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=8, pady=10)

        # ── Manual Insert Section ─────────────
        self._build_insert_section()

    def _build_insert_section(self):
        tk.Label(
            self, text="🛠️  Manual Insert (Demo Split)",
            bg="#1e1e2e", fg="#fab387",
            font=("Helvetica", 11, "bold")
        ).pack(anchor=tk.W, padx=12, pady=(5, 5))

        ins_frame = tk.Frame(self, bg="#313244", padx=10, pady=10)
        ins_frame.pack(fill=tk.X, padx=12, pady=5)

        # Grid layout cho insert fields
        # Video ID / Object
        tk.Label(ins_frame, text="Video ID:", bg="#313244", fg="#a6adc8").grid(row=0, column=0, sticky=tk.W)
        tk.Entry(ins_frame, textvariable=self.ins_vid, width=12, bg="#1e1e2e", fg="#cdd6f4").grid(row=0, column=1, padx=5, pady=2)
        
        tk.Label(ins_frame, text="Object:", bg="#313244", fg="#a6adc8").grid(row=0, column=2, sticky=tk.W)
        tk.Entry(ins_frame, textvariable=self.ins_obj, width=12, bg="#1e1e2e", fg="#cdd6f4").grid(row=0, column=3, padx=5, pady=2)

        # Start / End
        tk.Label(ins_frame, text="Start:", bg="#313244", fg="#a6adc8").grid(row=1, column=0, sticky=tk.W)
        tk.Entry(ins_frame, textvariable=self.ins_s, width=12, bg="#1e1e2e", fg="#cdd6f4").grid(row=1, column=1, padx=5, pady=2)

        tk.Label(ins_frame, text="End:", bg="#313244", fg="#a6adc8").grid(row=1, column=2, sticky=tk.W)
        tk.Entry(ins_frame, textvariable=self.ins_e, width=12, bg="#1e1e2e", fg="#cdd6f4").grid(row=1, column=3, padx=5, pady=2)

        tk.Button(
            ins_frame, text="➕  Insert Segment",
            bg="#a6e3a1", fg="#1e1e2e",
            font=("Helvetica", 9, "bold"),
            command=self._manual_insert
        ).grid(row=2, column=0, columnspan=4, pady=(10, 0), sticky=tk.EW)

    def _manual_insert(self):
        vid_id = self.ins_vid.get().strip()
        obj_id = self.ins_obj.get().strip()
        try:
            s = int(self.ins_s.get())
            e = int(self.ins_e.get())
        except ValueError:
            self._write("❌ Lỗi: Frame phải là số nguyên\n", "error")
            return

        # Nếu video chưa tồn tại, tạo mới
        if vid_id not in self.db.list_videos():
            from core.models import VideoObject
            new_obj = VideoObject(obj_id, {})
            new_obj.add_segment(s, e)
            self.db.add_video(vid_id, [new_obj], [], 100)
            # Cập nhật combobox ở App (thông qua master)
            app = self.master.master.master # PanedWindow -> Frame -> App
            if hasattr(app, "vid_combo"):
                app.vid_combo["values"] = self.db.list_videos()
                app.current_vid.set(vid_id)
        else:
            # Video đã có, chèn thêm segment vào RS-Tree trực tiếp
            data = self.db.library[vid_id]
            data["rs_tree"].insert_segment(obj_id, s, e)
            # Thêm vào OBJECTARRAY để visualize thanh segment
            if obj_id not in data["OBJECTARRAY"]:
                from core.models import VideoObject
                data["OBJECTARRAY"][obj_id] = VideoObject(obj_id, {})
            
            # Cập nhật segments cho chart (dù FST không update nhưng visualization vẫn lấy từ rs_tree)
            data["OBJECTARRAY"][obj_id].add_segment(s, e)

        self._write(f"✅ Đã chèn {obj_id} [{s}, {e}) vào {vid_id}\n", "success")
        
        # Refresh cây visualizer
        app = self.master.master.master
        if hasattr(app, "refresh_viz"):
            app.refresh_viz()

    def _build_form(self):
        """Xây dựng tất cả input fields (ẩn/hiện tùy query)."""
        self.field_frames = {}

        fields = [
            ("o",   "Object name (o):",       self.var_o),
            ("a",   "Activity name (a):",      self.var_a),
            ("p",   "Property name (p):",      self.var_p),
            ("z",   "Property value (z):",     self.var_z),
            ("s",   "Start frame (s):",        self.var_s),
            ("e",   "End frame (e):",          self.var_e),
        ]

        for key, label_text, var in fields:
            row = tk.Frame(self.form_frame, bg="#1e1e2e")
            row.pack(fill=tk.X, pady=3)

            tk.Label(
                row, text=label_text,
                bg="#1e1e2e", fg="#a6adc8",
                font=("Helvetica", 10),
                width=22, anchor=tk.W
            ).pack(side=tk.LEFT)

            tk.Entry(
                row, textvariable=var,
                bg="#313244", fg="#cdd6f4",
                insertbackground="#cdd6f4",
                font=("Helvetica", 10),
                relief=tk.FLAT, width=22
            ).pack(side=tk.LEFT, padx=4)

            self.field_frames[key] = row

    # ═══════════════════════════════════════════
    #  SHOW / HIDE FIELDS
    # ═══════════════════════════════════════════

    # Mỗi query cần những field nào
    FIELD_MAP = {
        0: ["o"],               # FindVideoWithObject
        1: ["a"],               # FindVideoWithActivity
        2: ["a", "p", "z"],     # FindVideoWithActivityandProp
        3: ["o", "p", "z"],     # FindVideoWithObjectandProp
        4: ["s", "e"],          # FindObjectsInVideo
        5: ["s", "e"],          # FindActivitiesInVideo
        6: ["s", "e"],          # FindActivitiesAndPropsinVideo
        7: ["s", "e"],          # FindObjectsAndPropsinVideo
    }

    def _on_query_change(self, event=None):
        idx = self.query_combo.current()
        needed = self.FIELD_MAP.get(idx, [])
        for key, frame in self.field_frames.items():
            if key in needed:
                frame.pack(fill=tk.X, pady=3)
            else:
                frame.pack_forget()

    # ═══════════════════════════════════════════
    #  RUN QUERY
    # ═══════════════════════════════════════════

    def _run_query(self):
        idx = self.query_combo.current()
        vid = self.current_vid.get()

        self._clear_result()

        if not self.db.list_videos():
            self._write("⚠ Chưa load dữ liệu!\n", "error")
            return

        try:
            if idx == 0:
                result = self.db.FindVideoWithObject(self.var_o.get().strip())
                self._display_triples(result, "FindVideoWithObject")

            elif idx == 1:
                result = self.db.FindVideoWithActivity(self.var_a.get().strip())
                self._display_triples(result, "FindVideoWithActivity")

            elif idx == 2:
                result = self.db.FindVideoWithActivityandProp(
                    self.var_a.get().strip(),
                    self.var_p.get().strip(),
                    self._parse_value(self.var_z.get().strip())
                )
                self._display_triples(result, "FindVideoWithActivityandProp")

            elif idx == 3:
                result = self.db.FindVideoWithObjectandProp(
                    self.var_o.get().strip(),
                    self.var_p.get().strip(),
                    self._parse_value(self.var_z.get().strip())
                )
                self._display_triples(result, "FindVideoWithObjectandProp")

            elif idx == 4:
                self._check_vid(vid)
                result = self.db.FindObjectsInVideo(
                    vid,
                    int(self.var_s.get()), int(self.var_e.get())
                )
                self._display_set(result, "FindObjectsInVideo")

            elif idx == 5:
                self._check_vid(vid)
                result = self.db.FindActivitiesInVideo(
                    vid,
                    int(self.var_s.get()), int(self.var_e.get())
                )
                self._display_set(result, "FindActivitiesInVideo")

            elif idx == 6:
                self._check_vid(vid)
                result = self.db.FindActivitiesAndPropsinVideo(
                    vid,
                    int(self.var_s.get()), int(self.var_e.get())
                )
                self._display_dict(result, "FindActivitiesAndPropsinVideo")

            elif idx == 7:
                self._check_vid(vid)
                result = self.db.FindObjectsAndPropsinVideo(
                    vid,
                    int(self.var_s.get()), int(self.var_e.get())
                )
                self._display_dict(result, "FindObjectsAndPropsinVideo")

        except ValueError as ve:
            self._write(f"❌ Lỗi input: {ve}\n", "error")
        except Exception as ex:
            self._write(f"❌ Lỗi: {ex}\n", "error")

    # ═══════════════════════════════════════════
    #  DISPLAY HELPERS
    # ═══════════════════════════════════════════

    def _display_triples(self, results: list, func_name: str):
        self._write(f"📌 {func_name}\n", "header")
        if not results:
            self._write("  (không tìm thấy kết quả)\n", "warning")
            return
        self._write(f"  Tìm thấy {len(results)} kết quả:\n", "success")
        for (vid, s, e) in results:
            self._write(f"  • Video : ", "key")
            self._write(f"{vid}\n", "value")
            self._write(f"    Segment: ", "key")
            self._write(f"[{s}, {e})\n", "value")

    def _display_set(self, results: set, func_name: str):
        self._write(f"📌 {func_name}\n", "header")
        if not results:
            self._write("  (không tìm thấy kết quả)\n", "warning")
            return
        self._write(f"  Tìm thấy {len(results)} items:\n", "success")
        for item in sorted(results):
            self._write(f"  • {item}\n", "value")

    def _display_dict(self, results: dict, func_name: str):
        self._write(f"📌 {func_name}\n", "header")
        if not results:
            self._write("  (không tìm thấy kết quả)\n", "warning")
            return
        self._write(f"  Tìm thấy {len(results)} items:\n", "success")
        for name, props in results.items():
            self._write(f"\n  ▸ {name}\n", "key")
            for k, v in props.items():
                self._write(f"    {k:15s}: ", "key")
                self._write(f"{v}\n", "value")

    def _write(self, text: str, tag: str = ""):
        self.result_text.config(state=tk.NORMAL)
        if tag:
            self.result_text.insert(tk.END, text, tag)
        else:
            self.result_text.insert(tk.END, text)
        self.result_text.see(tk.END)
        self.result_text.config(state=tk.DISABLED)

    def _clear_result(self):
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.config(state=tk.DISABLED)

    def _check_vid(self, vid: str):
        if not vid:
            raise ValueError("Chưa chọn video!")

    def _parse_value(self, val: str):
        """Thử parse số nguyên, nếu không được thì giữ nguyên string."""
        try:
            return int(val)
        except ValueError:
            try:
                return float(val)
            except ValueError:
                return val

    # ═══════════════════════════════════════════
    #  PUBLIC
    # ═══════════════════════════════════════════

    def set_video(self, vid_id: str):
        """Được gọi từ App khi user chọn video khác."""
        self._clear_result()
        self._write(f"▶  Video: {vid_id}\n", "header")
        data = self.db.library.get(vid_id)
        if data:
            entry = data["entry"]
            self._write(f"   Frames  : {entry.framenum}\n", "key")
            self._write(
                f"   Objects : "
                f"{', '.join(entry.objects[i].oid for i in range(len(entry.objects)))}\n",
                "value"
            )
            self._write(
                f"   Activities: "
                f"{', '.join(a.acid for a in entry.activities)}\n",
                "value"
            )