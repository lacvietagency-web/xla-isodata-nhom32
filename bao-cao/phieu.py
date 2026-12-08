"""Phiếu đánh giá mức độ hoàn thành công việc theo mẫu BM.T07 của Khoa (phiếu nhóm 24 môn Java chủ gửi 08/12)
→ nop/28_Nhom32_PhieuDanhGia.pdf. In ra, hai thành viên ký tay, scan lại rồi nộp.
Chạy: /opt/lucifer-agent/venv/bin/python bao-cao/phieu.py
"""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "nop" / "28_Nhom32_PhieuDanhGia.pdf"
CK = OUT.parent / "chu-ky"  # chữ ký <MSSV>.png, trong nop/ (gitignore), không đẩy lên repo công khai


def ky(m):
    f = CK / f"{m}.png"
    return f'<img src="data:image/png;base64,{base64.b64encode(f.read_bytes()).decode()}">' if f.exists() else ""

F = '"Times New Roman","Liberation Serif",serif'
SV = [("20231337", "Trịnh Hoàng Thành", "DCCNTT14.4",
       "Cài đặt ISODATA (gán cụm, cập nhật tâm, tách, gộp, loại cụm, điều kiện dừng); thực nghiệm TN2, TN3, TN4; "
       "làm web demo; viết Chương 2, Chương 3; quản lý mã nguồn trên GitHub"),
      ("20231645", "Bùi Huy Hùng", "DCCNTT14.5",
       "Tìm hiểu cơ sở lý thuyết; cài đặt K-Means và các chỉ số đánh giá; chuẩn bị tập ảnh; phân tích histogram; "
       "thực nghiệm TN1; viết Mở đầu, Chương 1")]
ds = "".join(f'<tr><td class="c k">{i}</td><td class="r">{m}</td><td class="r">{t}</td><td class="r">{l}</td><td></td></tr>'
             for i, (m, t, l, _) in enumerate(SV, 1))
dg = "".join(f'<tr class="dg"><td class="c r">{i}</td><td class="r">{t}</td><td class="r">{v}</td><td class="c r">100%</td><td class="c">{ky(m)}</td></tr>'
             for i, (m, t, _, v) in enumerate(SV, 1))
html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 0; }}
body {{ font-family: {F}; font-size: 13pt; line-height: 1.15; margin: 0; padding: 68pt 57pt 0 85pt; position: relative; min-height: 770pt; }}
.bm {{ position: absolute; top: 15pt; right: 56pt; }}
.pg {{ position: absolute; top: 800pt; left: 85pt; right: 57pt; text-align: center; }}
.hd {{ display: flex; justify-content: space-between; margin-left: -65pt; width: 554pt; text-align: center; }}
.hd > div:first-child {{ width: 268pt; }} .hd > div:last-child {{ width: 284pt; }}
.ul {{ margin: 2pt auto 0; border-top: 0.75pt solid #000; }}
h1 {{ font-size: 14pt; text-align: center; margin: 42pt 0 0; line-height: 1.3; }}
.sec {{ font-weight: bold; margin: 37pt 0 0; }} .it {{ font-weight: bold; margin: 0; line-height: 21pt; padding-left: 4pt; }}
table {{ border-collapse: collapse; table-layout: fixed; }} th, td {{ border: 0.75pt solid #000; padding: 1pt 5pt; vertical-align: middle; }}
th {{ font-weight: bold; text-align: center; }} .c {{ text-align: center; }} .r {{ color: #ff0000; }} .k {{ font-size: 12pt; }}
.t1 {{ margin: 14pt 0 0 -14pt; }} .t1 th {{ height: 27pt; }} .t1 td {{ height: 20pt; }}
.t2 {{ margin: 13pt 0 0 -5pt; }} .t2 td {{ height: 66pt; }} .t2 img {{ max-height: 46pt; max-width: 96pt; vertical-align: middle; }}
</style></head><body>
<div class="bm">BM.T07</div>
<div class="hd"><div>TRƯỜNG ĐẠI HỌC CÔNG NGHỆ ĐÔNG Á<br><b>KHOA CÔNG NGHỆ THÔNG TIN</b><div class="ul" style="width:132pt"></div></div>
<div><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b><br><b>Độc lập - Tự do - Hạnh phúc</b><div class="ul" style="width:144pt"></div></div></div>
<h1>PHIẾU ĐÁNH GIÁ MỨC ĐỘ HOÀN THÀNH CÔNG VIỆC<br>LÀM BÀI THI KẾT THÚC HỌC PHẦN</h1>
<p class="sec">I. THÔNG TIN CHUNG</p>
<p class="it" style="margin-top:8pt">1. Tên học phần: Xử lý ảnh và thị giác máy tính</p>
<p class="it">2. Tên lớp tín chỉ: Xử lý ảnh và thị giác máy tính-1-1-26(N06)</p>
<p class="it">3. Nhóm 32, Danh sách sinh viên thực hiện</p>
<table class="t1"><colgroup><col style="width:36pt"><col style="width:87pt"><col style="width:130pt"><col style="width:111pt"><col style="width:118pt"></colgroup>
<tr><th>TT</th><th>Mã sinh viên</th><th>Họ và tên SV</th><th>Lớp hành chính</th><th>Ghi chú</th></tr>{ds}</table>
<p class="sec" style="margin-top:22pt">II. ĐÁNH GIÁ</p>
<table class="t2"><colgroup><col style="width:30pt"><col style="width:95pt"><col style="width:171pt"><col style="width:70pt"><col style="width:107pt"></colgroup>
<tr><th>TT</th><th style="text-align:left">Họ và tên SV</th><th>Công việc được phân công</th><th>Mức độ hoàn thành</th><th>SV ký xác nhận</th></tr>{dg}</table>
<div class="pg">1</div>
</body></html>"""
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page()
    pg.set_content(html)
    pg.pdf(path=str(OUT), prefer_css_page_size=True)
    br.close()
print("ok", OUT)
