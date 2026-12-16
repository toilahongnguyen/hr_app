"""Tab CRUD cơ sở: các tab Nhân viên/Phòng ban/... đều kế thừa lớp này."""
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from ui.form_dialog import FormDialog


class CrudTab(ttk.Frame):
    table = ""        # tên bảng trong DB
    columns = []      # [(key, tiêu đề, độ rộng)]
    sql = ""          # câu SELECT, cột đầu tiên PHẢI là id

    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=10, pady=8)
        ttk.Button(bar, text="➕ Thêm", command=self.add).pack(side="left", padx=(0, 4))
        ttk.Button(bar, text="✏️ Sửa", command=self.edit).pack(side="left", padx=4)
        ttk.Button(bar, text="🗑 Xóa", command=self.delete).pack(side="left", padx=4)
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *_: self.render())
        ttk.Entry(bar, textvariable=self.search, width=28).pack(side="right")
        ttk.Label(bar, text="Tìm kiếm: ").pack(side="right")

        wrap = ttk.Frame(self)
        wrap.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tree = ttk.Treeview(wrap, columns=[c[0] for c in self.columns],
                                 show="headings", selectmode="browse")
        for key, head, width in self.columns:
            self.tree.heading(key, text=head)
            self.tree.column(key, width=width, anchor="w")
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda e: self.edit())

        self.rows = []
        self.refresh()

    # ----- các tab con override -----
    def get_fields(self):
        raise NotImplementedError

    def format_row(self, row):
        return row

    # ----- hiển thị dữ liệu -----
    def refresh(self):
        self.rows = self.db.query(self.sql)
        self.render()

    def render(self):
        kw = self.search.get().strip().lower()
        self.tree.delete(*self.tree.get_children())
        for r in self.rows:
            shown = self.format_row(r[1:])
            if kw and kw not in " ".join("" if v is None else str(v) for v in shown).lower():
                continue
            self.tree.insert("", "end", iid=str(r[0]),
                             values=["" if v is None else v for v in shown])

    def selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Chọn dòng", "Vui lòng chọn một dòng trong danh sách.")
            return None
        return int(sel[0])

    def ask(self, title, initial=None):
        dlg = FormDialog(self.winfo_toplevel(), title, self.get_fields(), initial)
        self.wait_window(dlg)
        return dlg.result

    # ----- thêm / sửa / xóa -----
    def add(self):
        data = self.ask("Thêm mới")
        if not data:
            return
        keys = list(data)
        try:
            self.db.execute(
                f"INSERT INTO {self.table} ({','.join(keys)}) VALUES ({','.join('?' * len(keys))})",
                [data[k] for k in keys])
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Lỗi", f"Dữ liệu bị trùng hoặc không hợp lệ.\n{e}")
            return
        self.refresh()

    def edit(self):
        rid = self.selected_id()
        if rid is None:
            return
        cur = self.db.conn.execute(f"SELECT * FROM {self.table} WHERE id=?", (rid,))
        cols = [d[0] for d in cur.description]
        initial = dict(zip(cols, cur.fetchone()))
        data = self.ask("Chỉnh sửa", initial)
        if not data:
            return
        sets = ",".join(f"{k}=?" for k in data)
        try:
            self.db.execute(f"UPDATE {self.table} SET {sets} WHERE id=?", [*data.values(), rid])
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Lỗi", f"Dữ liệu bị trùng hoặc không hợp lệ.\n{e}")
            return
        self.refresh()

    def delete(self):
        rid = self.selected_id()
        if rid is None:
            return
        if messagebox.askyesno("Xác nhận", "Bạn chắc chắn muốn xóa dòng này?"):
            self.db.execute(f"DELETE FROM {self.table} WHERE id=?", (rid,))
            self.refresh()
            