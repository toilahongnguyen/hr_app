"""Cửa sổ chính: gắn các tab vào Notebook."""
import tkinter as tk
from tkinter import ttk

from config import WINDOW_SIZE, WINDOW_TITLE
from database import Database
from tabs.attendance import AttendanceTab
from tabs.departments import DepartmentsTab
from tabs.employees import EmployeesTab
from tabs.leaves import LeavesTab
from tabs.payroll import PayrollTab


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(900, 500)
        self.db = Database()

        style = ttk.Style(self)
        style.theme_use("clam" if "clam" in style.theme_names() else "default")

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True)

        # Muốn thêm module mới: tạo file trong tabs/ rồi thêm 1 dòng vào đây
        tabs = [
            ("👥 Nhân viên", EmployeesTab),
            ("🏢 Phòng ban", DepartmentsTab),
            ("🕘 Chấm công", AttendanceTab),
            ("🌴 Nghỉ phép", LeavesTab),
            ("💰 Bảng lương", PayrollTab),
        ]
        for title, tab_cls in tabs:
            self.nb.add(tab_cls(self.nb, self.db), text=title)

        self.nb.bind("<<NotebookTabChanged>>", self.on_tab_changed)

    def on_tab_changed(self, _event):
        """Tự tải lại dữ liệu khi chuyển tab."""
        self.nametowidget(self.nb.select()).refresh()
