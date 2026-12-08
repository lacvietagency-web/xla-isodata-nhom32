"""Vẽ lại hình thực nghiệm cho báo cáo (dấu phẩy thập phân, tên ảnh gọn) bằng chính thuc_nghiem.py.

Chạy từ thư mục dự án: .venv/bin/python bao-cao/ve_hinh_bao_cao.py  -> bao-cao/assets/res/
Số liệu giống results/ vì cùng mã và cùng seed.
"""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
src = (D.parent / "thuc_nghiem.py").read_text(encoding="utf-8")
for a, b in [('OUT = "results"', f'OUT = "{D / "assets" / "res"}"'),
             ('"Ảnh cam (thầy)"', '"Ảnh cam"'), ('"Ảnh con đường (thầy)"', '"Ảnh con đường"'),
             ('"Ảnh giỏ chuối (thầy)"', '"Ảnh giỏ chuối"'),
             ('tieu_de += f"\\nđúng {acc * 100:.1f}%"', 'tieu_de += "\\nđúng " + f"{acc * 100:.1f}".replace(".", ",") + "%"')]:
    assert a in src, a
    src = src.replace(a, b)
exec(compile(src, "thuc_nghiem_bao_cao.py", "exec"), {"__name__": "__main__"})
