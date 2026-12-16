"""Tab Bảng lương (tính theo ngày công + xuất CSV)."""
import csv
import tkinter as tk
from datetime import date, datetime
from tkinter import filedialog, messagebox, ttk

from config import INSURANCE_RATE, STANDARD_DAYS


class PayrollTab(ttk.Frame):
    cols = [("code", "Mã NV", 80), ("name", "Họ tên", 180), ("dept", "Phòng ban", 120),
            ("base", "Lương cơ bản", 110), ("days", "Ngày công", 80),
            ("gross", "Lương theo công", 120), ("ins", "Bảo hiểm (10.5%)", 120),
            ("net", "Thực lĩnh", 120)]

    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.data = []

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=10, pady=8)
        ttk.Label(bar, text="Tháng (YYYY-MM): ").pack(side="left")
        self.month = tk.StringVar(value=date.today().strftime("%Y-%m"))
        ttk.Entry(bar, textvariable=self.month, width=10).pack(side="left", padx=4)
        ttk.Button(bar, text="Tính lương", command=self.calculate).pack(side="left", padx=4)
        ttk.Button(bar, text="Xuất CSV", command=self.export).pack(side="left", padx=4)

        wrap = ttk.Frame(self)
        wrap.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tree = ttk.Treeview(wrap, columns=[c[0] for c in self.cols], show="headings")
        for key, head, width in self.cols:
            self.tree.heading(key, text=head)
            self.tree.column(key, width=width, anchor="w")
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.total = ttk.Label(self, text="")
        self.total.pack(anchor="e", padx=12, pady=(0, 8))

    def refresh(self):
        pass  # tab này chỉ tính khi bấm nút

    def calculate(self):
        month = self.month.get().strip()
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            messagebox.showwarning("Sai định dạng", "Tháng phải có dạng YYYY-MM, ví dụ 2026-12.")
            return

        rows = self.db.query("""
            SELECT e.code, e.full_name, COALESCE(d.name, ''), e.base_salary,
                   (SELECT COUNT(DISTINCT a.work_date) FROM attendance a
                    WHERE a.employee_id = e.id AND a.work_date LIKE ? AND a.check_in IS NOT NULL)
            FROM employees e LEFT JOIN departments d ON d.id = e.department_id
            WHERE e.status <> 'Nghỉ việc' ORDER BY e.code""", (month + "-%",))

        self.data = []
        self.tree.delete(*self.tree.get_children())
        total_net = 0
        for code, name, dept, base, days in rows:
            base = base or 0
            gross = base / STANDARD_DAYS * min(days, STANDARD_DAYS)   # lương theo công
            ins = base * INSURANCE_RATE                               # bảo hiểm
            net = max(gross - ins, 0)                                 # thực lĩnh
            total_net += net
            self.data.append((code, name, dept, base, days, gross, ins, net))
            self.tree.insert("", "end", values=(code, name, dept, f"{base:,.0f}", days,
                                                f"{gross:,.0f}", f"{ins:,.0f}", f"{net:,.0f}"))
        self.total.config(text=f"Tổng thực lĩnh tháng {month}: {total_net:,.0f}")

    def export(self):
        if not self.data:
            messagebox.showinfo("Chưa có dữ liệu", "Hãy bấm 'Tính lương' trước.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            initialfile=f"bang_luong_{self.month.get()}.csv",
                                            filetypes=[("CSV", "*.csv")])
        if path:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow([c[1] for c in self.cols])
                w.writerows(self.data)
            messagebox.showinfo("Xong", f"Đã xuất: {path}")
