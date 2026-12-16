"""Tab Chấm công."""
from datetime import date, datetime

from options import employee_options
from ui.base_tab import CrudTab


class AttendanceTab(CrudTab):
    table = "attendance"
    columns = [("date", "Ngày", 110), ("code", "Mã NV", 90), ("name", "Họ tên", 200),
               ("in", "Giờ vào", 90), ("out", "Giờ ra", 90), ("hours", "Số giờ", 80)]
    sql = """SELECT a.id, a.work_date, e.code, e.full_name, a.check_in, a.check_out
             FROM attendance a JOIN employees e ON e.id = a.employee_id
             ORDER BY a.work_date DESC, e.code"""

    def format_row(self, r):
        """Thêm cột 'Số giờ' = giờ ra - giờ vào."""
        hours = ""
        if r[3] and r[4]:
            try:
                t1 = datetime.strptime(r[3], "%H:%M")
                t2 = datetime.strptime(r[4], "%H:%M")
                hours = f"{max((t2 - t1).total_seconds(), 0) / 3600:.1f}"
            except ValueError:
                pass
        return [*r, hours]

    def get_fields(self):
        return [
            {"key": "employee_id", "label": "Nhân viên", "kind": "combo", "required": True,
             "options": employee_options(self.db)},
            {"key": "work_date", "label": "Ngày làm việc", "kind": "date", "required": True,
             "default": lambda: date.today().isoformat()},
            {"key": "check_in", "label": "Giờ vào", "kind": "time", "default": "08:00"},
            {"key": "check_out", "label": "Giờ ra", "kind": "time", "default": "17:00"},
        ]
