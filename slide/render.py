"""Chụp từng slide + in PDF. Chạy bằng /opt/lucifer-agent/venv/bin/python (có playwright) từ thư mục slide/."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
TEN = "Nhom32_De28_ISODATA_TienDo"
H = Path(f"{TEN}.html").resolve(); Path("anh_slide").mkdir(exist_ok=True)
with sync_playwright() as pw:
    br = pw.chromium.launch(); p = br.new_page(viewport={"width": 1920, "height": 1120})
    p.goto(H.as_uri()); p.wait_for_timeout(2000)
    n = p.locator("section").count()
    for i in range(n):
        p.evaluate(f"go({i})"); p.wait_for_timeout(250)
        p.locator("#deck").screenshot(path=f"anh_slide/s{i+1:02d}.png")
    p.pdf(path=f"{TEN}.pdf", width="1920px", height="1080px", print_background=True)
    br.close()
ims = [Image.open(f"anh_slide/s{i+1:02d}.png").convert("RGB").resize((640, 360)) for i in range(n)]
sheet = Image.new("RGB", (640 * 3, 360 * ((n + 2) // 3)), "white")
for i, im in enumerate(ims): sheet.paste(im, ((i % 3) * 640, (i // 3) * 360))
sheet.save("tong_quan.jpg", quality=80); print("slides", n)
