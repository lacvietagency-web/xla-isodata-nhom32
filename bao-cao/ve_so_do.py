"""Chụp so_do.html → assets/fig/so_do_khoi.png, luu_do_isodata.png."""
from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).parent
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(device_scale_factor=2)
    pg.goto((D / "so_do.html").as_uri())
    pg.locator("#khoi").screenshot(path=str(D / "assets/fig/so_do_khoi.png"))
    pg.locator("#luudo").screenshot(path=str(D / "assets/fig/luu_do_isodata.png"))
    br.close()
print("ok")
