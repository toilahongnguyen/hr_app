"""Hộp thoại nhập liệu dùng chung.

field = {key, label, kind: text|number|date|time|combo, options, required, default}
"""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk


class FormDialog(tk.Toplevel):
    def __init__(self, parent, title, fields, initial=None):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        self.fields = fields
        self.result = None
        self.vars = {}
        self.combo_maps = {}
        initial = initial or {}

        body = ttk.Frame(self, padding=12)
        body.pack(fill="both", expand=True)

        for i, f in enumerate(fields):
            label = f["label"] + (" *" if f.get("required") else "")
            ttk.Label(body, text=label).grid(row=i, column=0, sticky="w", pady=4, padx=(0, 10))
            var = tk.StringVar()
            self.vars[f["key"]] = var
            value = initial.get(f["key"])
            if value is None and "default" in f:
                d = f["default"]
                value = d() if callable(d) else d

            if f["kind"] == "combo":
                opts = f["options"]
                self.combo_maps[f["key"]] = {lbl: val for val, lbl in opts}
                cb = ttk.Combobox(body, textvariable=var, values=[l for _, l in opts],
                                  state="readonly", width=32)
                cb.grid(row=i, column=1, pady=4)
                for val, lbl in opts:
                    if val == value:
                        var.set(lbl)
            else:
                ttk.Entry(body, textvariable=var, width=35).grid(row=i, column=1, pady=4)
                var.set("" if value is None else str(value))

        hints = {"date": "Ngày: YYYY-MM-DD", "time": "Giờ: HH:MM"}
        used = {f["kind"] for f in fields} & set(hints)
        if used:
            ttk.Label(body, foreground="gray",
                      text="   |   ".join(hints[k] for k in sorted(used))
                      ).grid(row=len(fields), column=0, columnspan=2, sticky="w", pady=(6, 0))

        btns = ttk.Frame(body)
        btns.grid(row=len(fields) + 1, column=0, columnspan=2, pady=(12, 0), sticky="e")
        ttk.Button(btns, text="Lưu", command=self.on_save).pack(side="left", padx=4)
        ttk.Button(btns, text="Hủy", command=self.destroy).pack(side="left")

        self.bind("<Return>", lambda e: self.on_save())
        self.bind("<Escape>", lambda e: self.destroy())
        self.grab_set()
        self.focus_set()

    def on_save(self):
        data = {}
        for f in self.fields:
            raw = self.vars[f["key"]].get().strip()
            kind = f["kind"]
            if not raw:
                if f.get("required"):
                    messagebox.showwarning("Thiếu dữ liệu", f"Vui lòng nhập: {f['label']}", parent=self)
                    return
                data[f["key"]] = None
                continue
            try:
                if kind == "combo":
                    raw = self.combo_maps[f["key"]][raw]
                elif kind == "number":
                    raw = float(raw.replace(",", ""))
                elif kind == "date":
                    datetime.strptime(raw, "%Y-%m-%d")
                elif kind == "time":
                    datetime.strptime(raw, "%H:%M")
            except (ValueError, KeyError):
                messagebox.showwarning("Sai định dạng", f"Giá trị không hợp lệ: {f['label']}", parent=self)
                return
            data[f["key"]] = raw
        self.result = data
        self.destroy()
