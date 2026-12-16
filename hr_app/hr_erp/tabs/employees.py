"""Tab Nhân viên."""
from datetime import date

from options import department_options
from ui.base_tab import CrudTab


class EmployeesTab(CrudTab):
    table = "employees"
    columns = [("code", "Mã NV", 80), ("name", "Họ tên", 170), ("gender", "Giới tính", 70),
               ("dob", "Ngày sinh", 90), ("phone", "SĐT", 100), ("dept", "Phòng ban", 120),
               ("pos", "Chức vụ", 120), ("salary", "Lương cơ bản", 110),
               ("start", "Ngày vào làm", 100), ("status", "Trạng thái", 90)]
    sql = """SELECT e.id, e.code, e.full_name, e.gender, e.dob, e.phone, d.name,
                    e.position, e.base_salary, e.start_date, e.status
             FROM employees e LEFT JOIN departments d ON d.id = e.department_id
             ORDER BY e.code"""

    def format_row(self, r):
        r = list(r)
        r[7] = f"{r[7]:,.0f}" if r[7] is not None else ""   # định dạng lương
        return r

    def get_fields(self):
        return [
            {"key": "code", "label": "Mã nhân viên", "kind": "text", "required": True},
            {"key": "full_name", "label": "Họ và tên", "kind": "text", "required": True},
            {"key": "gender", "label": "Giới tính", "kind": "combo",
             "options": [("Nam", "Nam"), ("Nữ", "Nữ"), ("Khác", "Khác")]},
            {"key": "dob", "label": "Ngày sinh", "kind": "date"},
            {"key": "phone", "label": "Số điện thoại", "kind": "text"},
            {"key": "email", "label": "Email", "kind": "text"},
            {"key": "department_id", "label": "Phòng ban", "kind": "combo",
             "options": department_options(self.db)},
            {"key": "position", "label": "Chức vụ", "kind": "text"},
            {"key": "base_salary", "label": "Lương cơ bản", "kind": "number", "default": 0},
            {"key": "start_date", "label": "Ngày vào làm", "kind": "date",
             "default": lambda: date.today().isoformat()},
            {"key": "status", "label": "Trạng thái", "kind": "combo", "default": "Đang làm",
             "options": [("Đang làm", "Đang làm"), ("Thử việc", "Thử việc"),
                         ("Nghỉ việc", "Nghỉ việc")]},
        ]
