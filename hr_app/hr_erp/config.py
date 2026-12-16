"""Cấu hình chung - sửa các hằng số ở đây."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "hr.db")

WINDOW_TITLE = "Quản lý nhân sự Công ty TNHH ABC"
WINDOW_SIZE = "1150x620"

STANDARD_DAYS = 26          # số ngày công chuẩn / tháng
INSURANCE_RATE = 0.105      # BHXH 8% + BHYT 1.5% + BHTN 1% (phần người lao động)
