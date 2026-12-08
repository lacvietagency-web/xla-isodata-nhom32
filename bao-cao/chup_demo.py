"""Chụp màn hình web demo (demo_web.py đang chạy ở PORT) cho Chương 2."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else "8766"
OUT = Path(__file__).parent / "assets" / "fig"
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=1.5)
    pg.goto(f"http://127.0.0.1:{PORT}/")
    pg.select_option("#anh", "anhgiochuoi")
    pg.click("#nut")
    pg.wait_for_selector("#kq img", timeout=60000)
    pg.wait_for_timeout(800)
    pg.screenshot(path=str(OUT / "demo_giochuoi_full.png"), full_page=True)
    pg.screenshot(path=str(OUT / "demo_giochuoi.png"))
    pg.select_option("#anh", "tong_hop")
    pg.fill("#k_km", "8")
    pg.check("#mau_nhan")
    pg.click("#nut")
    pg.wait_for_timeout(1500)
    pg.wait_for_function("document.querySelector('#tt') && !/Đang/.test(document.querySelector('#tt').innerText)", timeout=60000)
    pg.wait_for_timeout(800)
    pg.screenshot(path=str(OUT / "demo_tonghop_full.png"), full_page=True)
    br.close()
print("ok")
