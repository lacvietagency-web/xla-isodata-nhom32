"""Phiếu đánh giá mức độ hoàn thành công việc (đề 28, nhóm 32, 2 thành viên) → nop/28_Nhom32_PhieuDanhGia.pdf.
In ra, hai thành viên ký tay, scan lại rồi nộp. Chạy: /opt/lucifer-agent/venv/bin/python bao-cao/phieu.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "nop" / "28_Nhom32_PhieuDanhGia.pdf"
F = '"Times New Roman","Liberation Serif",serif'
html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 1.5cm 2cm 1.2cm 3cm; }} body {{ font-family: {F}; font-size: 13pt; line-height: 1.35; margin: 0; }} p {{ margin: 6pt 0; }}
.hd {{ display: flex; justify-content: space-between; text-align: center; font-size: 11pt; white-space: nowrap; }} .hd b {{ display: block; }}
h1 {{ text-align: center; font-size: 15pt; margin: 16pt 0 4pt; }} .c {{ text-align: center; margin: 0; }}
table.i td {{ padding: 1pt 6pt 1pt 0; vertical-align: top; }} table.i td:first-child {{ white-space: nowrap; }}
table.t {{ table-layout: fixed; border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 11.5pt; line-height: 1.3; }}
table.t th, table.t td {{ border: 1px solid #000; padding: 5pt; vertical-align: top; }} table.t th {{ background: #eee; }}
td.k {{ height: 1.6cm; }}
.sig {{ display: flex; justify-content: flex-end; margin-top: 10pt; text-align: center; }} .sig div {{ width: 8cm; }}
</style></head><body>
<div class="hd"><div>TRƯỜNG ĐẠI HỌC CÔNG NGHỆ ĐÔNG Á<b>KHOA CÔNG NGHỆ THÔNG TIN</b></div>
<div><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b>Độc lập - Tự do - Hạnh phúc</div></div>
<h1>PHIẾU ĐÁNH GIÁ MỨC ĐỘ HOÀN THÀNH CÔNG VIỆC</h1>
<p class="c">Học phần: Xử lý ảnh và thị giác máy tính (IT3243) – Học kỳ I, năm học 2026 – 2027</p>
<table class="i" style="margin-top:12pt">
<tr><td>Mã đề thi:</td><td><b>28</b></td></tr>
<tr><td>Tên đề tài:</td><td>Phân cụm ảnh bằng thuật toán ISODATA</td></tr>
<tr><td>Lớp học phần:</td><td>N06</td></tr>
<tr><td>Nhóm:</td><td>32 (02 thành viên)</td></tr>
<tr><td>Giảng viên:</td><td>ThS. Đặng Khánh Trung</td></tr>
</table>
<table class="t"><thead><tr><th style="width:1cm">STT</th><th style="width:2.8cm">Họ và tên</th><th style="width:2cm">MSSV</th><th>Nhiệm vụ được giao</th><th style="width:1.8cm">Mức độ hoàn thành</th><th style="width:2.2cm">Ký tên</th></tr></thead>
<tbody>
<tr><td style="text-align:center">1</td><td>Trịnh Hoàng Thành<br><i>(Trưởng nhóm)</i></td><td>20231337</td>
<td>Cài đặt ISODATA (gán cụm, cập nhật tâm, tách, gộp, loại cụm, điều kiện dừng); thực nghiệm TN2, TN3, TN4; làm web demo; viết Chương 2, Chương 3; đưa mã nguồn lên GitHub.</td>
<td style="text-align:center">100%</td><td class="k"></td></tr>
<tr><td style="text-align:center">2</td><td>Bùi Huy Hùng</td><td>20231645</td>
<td>Tìm hiểu cơ sở lý thuyết; cài đặt K-Means và các chỉ số đánh giá; chuẩn bị tập ảnh; phân tích histogram; thực nghiệm TN1; viết Mở đầu, Chương 1.</td>
<td style="text-align:center">100%</td><td class="k"></td></tr>
</tbody></table>
<p>Công việc chung của cả nhóm: thống nhất tham số, kiểm tra chéo kết quả, viết Kết luận, chuẩn bị nội dung trình bày.</p>
<p>Nhóm cam kết nội dung báo cáo và mã nguồn do nhóm thực hiện; số liệu thực nghiệm được chạy từ mã nguồn của đề tài.</p>
<div class="sig"><div><i>Hà Nội, ngày ...... tháng 12 năm 2026</i><br><b>TRƯỞNG NHÓM</b><br><i>(Ký và ghi rõ họ tên)</i><div style="height:1.6cm"></div><b>Trịnh Hoàng Thành</b></div></div>
</body></html>"""
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page()
    pg.set_content(html)
    pg.pdf(path=str(OUT), prefer_css_page_size=True)
    br.close()
print("ok", OUT)
