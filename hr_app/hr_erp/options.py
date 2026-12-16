"""Hàm lấy danh sách lựa chọn cho các ô combobox (dùng chung nhiều tab)."""


def department_options(db):
    return [(None, "(Không)")] + [
        (r[0], r[1]) for r in db.query("SELECT id, name FROM departments ORDER BY name")
    ]


def employee_options(db):
    return [
        (r[0], f"{r[1]} - {r[2]}")
        for r in db.query("SELECT id, code, full_name FROM employees ORDER BY code")
    ]
