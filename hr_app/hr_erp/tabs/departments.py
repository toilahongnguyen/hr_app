"""Tab Phòng ban."""
from ui.base_tab import CrudTab


class DepartmentsTab(CrudTab):
    table = "departments"
    columns = [("name", "Tên phòng ban", 250),
               ("description", "Mô tả", 450),
               ("count", "Số nhân viên", 110)]
    sql = """SELECT d.id, d.name, d.description,
                    (SELECT COUNT(*) FROM employees e WHERE e.department_id = d.id)
             FROM departments d ORDER BY d.name"""

    def get_fields(self):
        return [
            {"key": "name", "label": "Tên phòng ban", "kind": "text", "required": True},
            {"key": "description", "label": "Mô tả", "kind": "text"},
        ]
