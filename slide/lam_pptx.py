"""PPTX trình chiếu: mỗi slide là ảnh chụp 1920x1080, lời nói nằm trong phần Notes. Chạy bằng .venv của dự án."""
import json
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu
TEN = "Nhom32_De28_ISODATA_TienDo"
loi = json.loads(Path("loi_noi.json").read_text())
prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
for i, note in enumerate(loi):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.shapes.add_picture(f"anh_slide/s{i+1:02d}.png", 0, 0, prs.slide_width, prs.slide_height)
    s.notes_slide.notes_text_frame.text = note
prs.save(f"{TEN}.pptx"); print("pptx", len(loi))
