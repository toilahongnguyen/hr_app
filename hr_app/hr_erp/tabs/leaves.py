"""Tab Nghỉ phép."""
from datetime import date

from options import employee_options
from ui.base_tab import CrudTab


class LeavesTab(CrudTab):
    table = "leaves"
    columns = [("code", "Mã NV", 90), ("name", "Họ tên", 180), ("from", "Từ ngày", 100),
               ("to", "Đến ngày", 100), ("reason", "Lý do", 300), ("status", "Trạng thái", 100)]
    sql = """SELECT l.id, e.code, e.full_name, l.from_date, l.to_date, l.reason, l.status
             FROM leaves l JOIN employees e ON e.id = l.employee_id
             ORDER BY l.from_date DESC"""

    def get_fields(self):
        today = lambda: date.today().isoformat()
        return [
            {"key": "employee_id", "label": "Nhân viên", "kind": "combo", "required": True,
             "options": employee_options(self.db)},
            {"key": "from_date", "label": "Từ ngày", "kind": "date", "required": True, "default": today},
            {"key": "to_date", "label": "Đến ngày", "kind": "date", "required": True, "default": today},
            {"key": "reason", "label": "Lý do", "kind": "text"},
            {"key": "status", "label": "Trạng thái", "kind": "combo", "default": "Chờ duyệt",
             "options": [("Chờ duyệt", "Chờ duyệt"), ("Đã duyệt", "Đã duyệt"),
                         ("Từ chối", "Từ chối")]},
        ]
