"""Slide tiến độ giữa kỳ - Đề 28 ISODATA. HTML tự chứa 1920x1080 (←/→, N = lời nói), rồi render.py in PDF + PPTX.
Khung dựng lại từ bộ slide môn Đồ án (mkdeck6.py). Chạy từ thư mục gốc dự án: .venv/bin/python slide/mkslide.py
"""
import base64
import csv
import html
import json
import pathlib
import sys

import cv2
import numpy as np

GOC = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
from isodata import gan_cum, isodata  # noqa: E402

R = GOC / "results"
NAVY, INK, PAPER, ORANGE, BLUE, MUTE, CARD = "#142B4B", "#142B4B", "#F2F5FB", "#F5BA6E", "#2454B8", "#4A5A72", "#1D3A60"
KQ = json.loads((R / "ket_qua.json").read_text())
TN1 = {d["anh"]: d for d in csv.DictReader(open(R / "tn1_so_sanh.csv"))}
_tl = [float(d["iso_tg"]) / float(d["km_tg"]) for d in TN1.values()]
CHAM = f"{min(_tl):.1f}–{max(_tl):.1f}".replace(".", ",")  # ISODATA chậm hơn K-Means bao nhiêu lần


def b64(path_or_bytes, mime="image/png"):
    b = path_or_bytes if isinstance(path_or_bytes, bytes) else pathlib.Path(path_or_bytes).read_bytes()
    return f"data:{mime};base64,{base64.b64encode(b).decode()}"


def img(path, alt, style):
    return f'<img src="{b64(path)}" alt="{html.escape(alt)}" style="{style}">'


def head(kicker, title, dark=False):
    return (f'<div class="hd"><p class="kick" style="color:{ORANGE if dark else BLUE}">{kicker}</p>'
            f'<h2 style="color:{PAPER if dark else INK}">{title}</h2></div>')


def slide(sid, body, notes, dark=False, gap=40):
    bg, fg = (NAVY, PAPER) if dark else (PAPER, INK)
    return (f'<section id="{sid}" style="background:{bg};color:{fg};gap:{gap}px">{body}'
            f'<aside>{html.escape(notes)}</aside></section>')


def cards(items, dark=True):
    bg, t, p = (CARD, PAPER, "#C9D6EA") if dark else ("#FBFCFE", INK, MUTE)
    return '<div class="row">' + "".join(
        f'<div class="card" style="background:{bg}"><p class="num" style="color:{ORANGE if dark else BLUE}">{n}</p>'
        f'<h3 style="color:{t}">{h3}</h3><p style="color:{p}">{txt}</p></div>' for n, h3, txt in items) + "</div>"


def rules(h3, items, w=560):
    return (f'<div class="rules" style="flex:0 0 auto;width:{w}px"><h3>{h3}</h3><ul>'
            + "".join(f"<li>{x}</li>" for x in items) + "</ul></div>")


FIG = "object-fit:contain;background:#FFFFFF;border-radius:16px"


def anh_bia():
    """Ảnh bìa: ảnh giỏ chuối gốc và kết quả ISODATA ở độ phân giải đầy đủ
    (học tâm trên ảnh thu nhỏ 320 px như thực nghiệm, rồi gán cụm cho mọi điểm ảnh gốc)."""
    goc = cv2.cvtColor(cv2.imread(str(GOC / "data/anhgiochuoi.webp")), cv2.COLOR_BGR2RGB)
    nho = cv2.resize(goc, (320, round(goc.shape[0] * 320 / goc.shape[1])), interpolation=cv2.INTER_AREA)
    r = isodata(nho.reshape(-1, 3).astype(float), seed=0, **KQ["tham_so"])
    nhan, _ = gan_cum(goc.reshape(-1, 3).astype(float), r["tam"])
    kq = np.clip(r["tam"][nhan], 0, 255).astype(np.uint8).reshape(goc.shape)
    ghep = np.concatenate([goc, np.full((goc.shape[0], 12, 3), 255, np.uint8), kq], 1)
    ok, buf = cv2.imencode(".jpg", cv2.cvtColor(ghep, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return b64(buf.tobytes(), "image/jpeg"), len(r["tam"])


S = []
bia, k_bia = anh_bia()

# 1 - bìa
S.append(slide("bia", f'''
<div style="display:flex;flex-direction:column;gap:40px;flex:1;justify-content:center">
<div style="display:flex;flex-direction:column;gap:22px">
<p class="kick" style="color:{ORANGE};letter-spacing:2px;text-transform:uppercase">Báo cáo tiến độ bài tập lớn giữa kỳ</p>
<h1>Phân cụm ảnh bằng thuật toán ISODATA</h1>
<p style="font-size:36px;color:{PAPER};font-weight:600">Đề 28 · so sánh với K-Means trên cùng tập ảnh</p>
</div>
<div class="row" style="gap:56px;align-items:center">
<figure style="flex:0 0 1060px"><img src="{bia}" alt="Ảnh giỏ chuối gốc và ảnh sau phân cụm ISODATA {k_bia} cụm" style="width:1060px;height:398px;object-fit:contain;border-radius:12px;background:#fff">
<figcaption style="color:#C9D6EA">Ảnh gốc (trái) và kết quả ISODATA tự tìm {k_bia} cụm màu (phải)</figcaption></figure>
<p style="font-size:28px;line-height:1.6;color:#C9D6EA">Học phần: Xử lý ảnh và thị giác máy tính (IT3243) · Lớp N06<br>
<b style="color:{PAPER}">Nhóm 32</b><br>Trịnh Hoàng Thành · 20231337<br>Bùi Huy Hùng · 20231645<br>
Giảng viên: <b style="color:{PAPER}">ThS. Đặng Khánh Trung</b></p>
</div></div>''',
    "Em chào thầy và các bạn. Nhóm 32 chúng em làm đề 28: phân cụm ảnh bằng thuật toán ISODATA và so sánh với K-Means. "
    "Ảnh bên trái là ảnh giỏ chuối thầy gửi, bên phải là kết quả ISODATA: thuật toán tự tìm ra số cụm màu, không cần cho trước. "
    "Hôm nay nhóm báo cáo những gì đã làm được và kết quả thực nghiệm sơ bộ.", dark=True, gap=0))

# 2 - đề bài
S.append(slide("de-bai", head("Đề 28 · yêu cầu", "Đề bài yêu cầu bốn việc, nhóm đã làm cả bốn") + f'''
<p class="quote">“Cài đặt các bước gán cụm và cập nhật tâm; mô phỏng cơ chế tách hoặc gộp cụm ở mức cơ bản;
kết hợp histogram để phân tích các cụm và so sánh với K-Means trên cùng tập ảnh.”</p>''' + cards([
    ("1", "Gán cụm, cập nhật tâm", "Tự cài bằng NumPy, khoảng cách Euclid trên màu (R, G, B) như bài giảng 6.2."),
    ("2", "Tách và gộp cụm", "Đủ 3 cơ chế: tách cụm phân tán lớn, gộp cụm gần nhau, loại cụm quá nhỏ."),
    ("3", "Histogram phân tích cụm", "Histogram mức xám tô màu theo từng cụm: thấy mỗi cụm chiếm dải sáng nào."),
    ("4", "So sánh với <span style='white-space:nowrap'>K-Means</span>", "Cùng 7 ảnh, cùng số cụm, 5 lần khởi tạo; đo PSNR, Davies–Bouldin, Silhouette, thời gian."),
], dark=False),
    "Đề 28 yêu cầu bốn việc: cài đặt bước gán cụm và cập nhật tâm, mô phỏng tách và gộp cụm, dùng histogram để phân tích các cụm, "
    "và so sánh với K-Means trên cùng tập ảnh. Đến giữa kỳ nhóm đã có chương trình chạy được cho cả bốn việc và có kết quả thực nghiệm sơ bộ.", gap=32))

# 3 - phân công
S.append(slide("phan-cong", head("Nhóm 32", "Thành viên và phân công", True) + '''
<table class="plan">
<tr><th style="width:30%">Thành viên</th><th>Công việc</th><th style="width:14%">Tiến độ</th></tr>
<tr><td>Trịnh Hoàng Thành<br><span class="sub">20231337</span></td><td>Cài đặt ISODATA: gán cụm, cập nhật tâm, tách / gộp / loại cụm; thực nghiệm tham số và ảnh có nhãn; tổng hợp slide</td><td>Xong phần cài đặt</td></tr>
<tr><td>Bùi Huy Hùng<br><span class="sub">20231645</span></td><td>Cơ sở lý thuyết; cài đặt K-Means và các chỉ số đánh giá (PSNR, Davies–Bouldin, Silhouette); chuẩn bị dữ liệu; phân tích histogram</td><td>Xong phần cài đặt</td></tr>
<tr><td>Cả nhóm</td><td>Mở rộng thực nghiệm, viết báo cáo 20–50 trang, đẩy mã nguồn lên GitHub</td><td>Đang làm</td></tr>
</table>''',
    "Nhóm có hai thành viên. Thành cài đặt thuật toán ISODATA và chạy các thực nghiệm về tham số. Hùng phụ trách cơ sở lý thuyết, "
    "cài đặt K-Means cùng các chỉ số đánh giá, chuẩn bị dữ liệu và phân tích histogram. Phần cài đặt đã xong; nửa sau học kỳ cả nhóm "
    "mở rộng thực nghiệm và viết báo cáo.", dark=True))

# 4 - lý thuyết
S.append(slide("ly-thuyet", head("Cơ sở lý thuyết", "K-Means cần biết trước k, ISODATA tự điều chỉnh số cụm") + f'''
<div class="row" style="gap:40px">
<div class="card" style="background:#FBFCFE"><p class="num" style="color:{BLUE}">K-Means</p>
<ul><li>Chọn ngẫu nhiên k tâm</li><li>Gán mỗi điểm ảnh về tâm gần nhất (Euclid trên màu)</li>
<li>Tâm mới = trung bình các điểm của cụm</li><li>Lặp tới khi tâm dịch &lt; ε</li></ul>
<p style="color:{MUTE}"><b style="color:{INK}">Hạn chế:</b> phải đoán đúng k; kết quả phụ thuộc tâm khởi tạo.</p></div>
<div class="card" style="background:#FBFCFE"><p class="num" style="color:{BLUE}">ISODATA</p>
<ul><li>Giống K-Means ở bước gán và cập nhật</li>
<li><b>Tách</b> cụm có độ lệch chuẩn σ<sub>max</sub> &gt; θ<sub>S</sub></li>
<li><b>Gộp</b> hai cụm có tâm cách nhau &lt; θ<sub>C</sub></li>
<li><b>Loại</b> cụm có ít hơn θ<sub>N</sub> điểm</li></ul>
<p style="color:{MUTE}"><b style="color:{INK}">Tham số:</b> K mong muốn, θ<sub>N</sub>, θ<sub>S</sub>, θ<sub>C</sub>, L cặp gộp mỗi vòng, I vòng tối đa.</p></div>
</div>''',
    "K-Means gán mỗi điểm ảnh về tâm gần nhất theo khoảng cách Euclid trên giá trị màu, rồi cập nhật tâm bằng trung bình, lặp tới khi tâm không đổi. "
    "Nhược điểm là phải cho trước số cụm k và kết quả phụ thuộc tâm khởi tạo. ISODATA giữ nguyên hai bước đó nhưng thêm ba cơ chế: "
    "tách cụm có độ lệch chuẩn lớn hơn ngưỡng theta S, gộp hai cụm có tâm gần hơn ngưỡng theta C, và loại cụm quá ít điểm. "
    "Nhờ đó số cụm tự điều chỉnh qua các vòng lặp. Thuật toán do Ball và Hall đề xuất năm 1965.", gap=32))

# 5 - quy trình
buoc = ["Khởi tạo k<sub>init</sub> tâm ngẫu nhiên", "Gán cụm + loại cụm nhỏ + cập nhật tâm<br><span class='sub'>(lặp tới khi tâm dịch &lt; 0,2)</span>",
        "Tính D<sub>j</sub> trong cụm và D toàn ảnh", "Quyết định tách hay gộp", "2 vòng liền không đổi?<br><span class='sub'>sai → quay lại bước 2</span>",
        "Ảnh phân cụm<br><span class='sub'>mỗi điểm = màu tâm cụm</span>"]
luong = "".join(f'<div class="step"><b>{i + 1}</b><span>{t}</span></div>' + ('<div class="arrow">→</div>' if i < len(buoc) - 1 else "")
                for i, t in enumerate(buoc))
S.append(slide("quy-trinh", head("Thuật toán", "Quy trình ISODATA nhóm cài đặt") + f'''
<div class="flow">{luong}</div>
<table class="spec">
<tr><th style="width:22%">Khi nào</th><th style="width:40%">Làm gì</th><th>Công thức</th></tr>
<tr><td>Ít cụm (N<sub>c</sub> ≤ K/2) hoặc vòng lẻ</td><td><b>Tách</b> cụm j nếu σ<sub>max</sub> &gt; θ<sub>S</sub> và cụm đủ lớn, phân tán hơn mức trung bình</td><td>z<sup>±</sup> = z<sub>j</sub> ± 0,5·σ<sub>max</sub> theo kênh màu có σ lớn nhất</td></tr>
<tr><td>Nhiều cụm (N<sub>c</sub> ≥ 2K) hoặc vòng chẵn</td><td><b>Gộp</b> tối đa L cặp có khoảng cách tâm &lt; θ<sub>C</sub>, cặp gần nhất trước</td><td>z = (N<sub>i</sub>z<sub>i</sub> + N<sub>j</sub>z<sub>j</sub>) / (N<sub>i</sub> + N<sub>j</sub>)</td></tr>
<tr><td>Mỗi lần gán cụm</td><td><b>Loại</b> cụm có ít hơn θ<sub>N</sub> điểm (1% số điểm ảnh)</td><td>điểm của cụm bị loại được gán lại sang cụm gần nhất</td></tr>
</table>''',
    "Đây là quy trình nhóm cài đặt. Khởi tạo một số tâm ngẫu nhiên, rồi lặp gán cụm và cập nhật tâm cho tới khi tâm ổn định. "
    "Sau đó tính khoảng cách trung bình trong từng cụm và toàn ảnh để quyết định: nếu còn ít cụm hoặc ở vòng lẻ thì xét tách cụm phân tán lớn, "
    "tâm mới đặt lệch về hai phía theo kênh màu có độ lệch chuẩn lớn nhất; nếu nhiều cụm hoặc vòng chẵn thì gộp các cặp tâm gần nhau, tâm mới là trung bình có trọng số. "
    "Cụm quá nhỏ bị loại. Hai vòng liền không có tách hay gộp thì dừng. "
    "Điểm nhóm phải chỉnh khi cài: ban đầu mỗi vòng chỉ gán một lần, hai tâm vừa tách chưa kịp xa nhau đã bị gộp lại nên thuật toán dao động mãi; "
    "nhóm cho lặp gán và cập nhật tới khi tâm ổn định rồi mới xét tách gộp.", gap=30))

# 6 - cài đặt
code = html.escape('''def _tach(X, nhan, C, dem, Dj, D, K, nmin, theta_s, he_so=0.5):
    for j in range(len(C)):
        sigma = X[nhan == j].std(0)          # độ lệch chuẩn R, G, B
        m = sigma.argmax()
        du_lon = (Dj[j] > D and dem[j] > 2*(nmin+1)) or len(C) <= K//2
        if sigma[m] > theta_s and du_lon:
            g = np.zeros(3); g[m] = he_so * sigma[m]
            tam_moi += [C[j] + g, C[j] - g]  # tách thành 2 tâm

def _gop(C, dem, theta_c, L):
    d = khoang_cach(C, C)                    # khoảng cách giữa các tâm
    cap = sorted(cặp (i, j) có d[i, j] < theta_c)[:L]
    for i, j in cap:                         # mỗi cụm gộp tối đa 1 lần
        z = (dem[i]*C[i] + dem[j]*C[j]) / (dem[i] + dem[j])''')
S.append(slide("cai-dat", head("Cài đặt", "Tự cài toàn bộ thuật toán bằng NumPy") + f'''
<div class="row" style="gap:40px;align-items:stretch">
<figure style="flex:1"><pre class="code">{code}</pre><figcaption>Rút gọn từ <code>isodata.py</code> (hàm _tach, _gop)</figcaption></figure>
{rules("Công cụ", [
    "Python 3.12, <b>NumPy</b>: ISODATA, K-Means, các chỉ số đánh giá đều tự viết",
    "OpenCV chỉ để đọc ảnh và thu nhỏ; Matplotlib vẽ hình",
    "SciPy chỉ dùng ghép cụm với nhãn chuẩn khi chấm độ chính xác",
    "Có hàm tự kiểm: 3 đám màu tách biệt → ISODATA tìm đúng 3 cụm dù khởi tạo 1 hay 8 tâm",
    "Mã: <code>isodata.py</code> (thuật toán), <code>thuc_nghiem.py</code> (4 thực nghiệm)"], w=600)}
</div>''',
    "Toàn bộ thuật toán nhóm tự viết bằng NumPy, không gọi cv2.kmeans hay thư viện học máy, đúng yêu cầu tự cài đặt thuật toán cốt lõi. "
    "Bên trái là phần lõi của hai hàm tách và gộp, đã rút gọn. OpenCV chỉ dùng để đọc và thu nhỏ ảnh. "
    "Chương trình có hàm tự kiểm: với ba đám màu tách biệt, ISODATA phải tìm đúng ba cụm dù khởi tạo một hay tám tâm.", gap=30))

# 7 - dữ liệu & đánh giá
kt = {k: "×".join(map(str, v["kich_thuoc"][::-1])) for k, v in KQ["anh"].items()}
S.append(slide("du-lieu", head("Thực nghiệm", "Dữ liệu và cách đánh giá") + f'''
<div class="row" style="gap:40px;align-items:flex-start">
<table class="spec" style="flex:1">
<tr><th style="width:36%">Ảnh</th><th>Nguồn</th><th style="width:16%">Kích thước</th></tr>
<tr><td>Cam, Con đường, Giỏ chuối</td><td>Ảnh thầy gửi nhóm lớp (14/11)</td><td>{kt["anhcam"]}<br>{kt["anhconduong"]}<br>{kt["anhgiochuoi"]}</td></tr>
<tr><td>Coffee, Chelsea, Astronaut</td><td>Ảnh mẫu công khai của scikit-image</td><td>{kt["coffee"]}<br>{kt["chelsea"]}<br>{kt["astronaut"]}</td></tr>
<tr><td>Ảnh tổng hợp</td><td>Nhóm tự sinh: 5 vùng màu + nhiễu Gauss σ = 15, <b>có nhãn chuẩn</b></td><td>{kt["tong_hop"]}</td></tr>
</table>
{rules("Chỉ số đo", [
    "<b>K*</b>: số cụm ISODATA tự tìm",
    "<b>PSNR</b> (dB) giữa ảnh gốc và ảnh phân cụm: cao = giữ màu tốt",
    "<b>Davies–Bouldin</b>: thấp = cụm gọn, tách xa nhau",
    "<b>Silhouette</b>: gần 1 = điểm ảnh đúng cụm",
    "<b>Độ chính xác</b> trên ảnh có nhãn; thời gian chạy",
    "Mỗi ảnh chạy 5 lần khởi tạo, lấy trung bình"], w=620)}
</div>
<p style="font-size:26px;color:{MUTE}">Tham số chính: K = 6, k<sub>init</sub> = 4, θ<sub>S</sub> = 25, θ<sub>C</sub> = 30, θ<sub>N</sub> = 1% số điểm ảnh, L = 2. Ảnh thu nhỏ cạnh dài 320 px. K-Means dùng đúng số cụm K* mà ISODATA tìm được để so sánh công bằng.</p>''',
    "Tập ảnh gồm bảy ảnh: ba ảnh thầy gửi trên nhóm lớp, ba ảnh mẫu công khai của thư viện scikit-image, và một ảnh tổng hợp nhóm tự sinh có năm vùng màu cộng nhiễu, "
    "ảnh này có nhãn chuẩn nên đo được độ chính xác. Nhóm đo số cụm tìm được, PSNR giữa ảnh gốc và ảnh phân cụm, chỉ số Davies-Bouldin, Silhouette, độ chính xác và thời gian. "
    "Mỗi ảnh chạy năm lần với năm cách khởi tạo khác nhau. Để công bằng, K-Means được cho đúng số cụm mà ISODATA tìm ra.", gap=28))

# 8 - kết quả trực quan
S.append(slide("truc-quan", head("Kết quả", "Ảnh của thầy: cùng số cụm, kết quả gần giống nhau") +
    img(R / "phan_cum_anhgiochuoi.png", "Ảnh giỏ chuối: gốc, K-Means 10 cụm, ISODATA tự tìm 10 cụm", f"width:1664px;height:400px;{FIG}") +
    img(R / "phan_cum_anhconduong.png", "Ảnh con đường: gốc, K-Means 5 cụm, ISODATA tự tìm 5 cụm", f"width:1664px;height:400px;{FIG}"),
    "Đây là kết quả trên hai ảnh thầy gửi. Với ảnh giỏ chuối, ISODATA tự tìm ra 10 cụm; với ảnh con đường là 5 cụm. "
    "Khi cho K-Means đúng số cụm đó, hai kết quả gần như giống nhau: ISODATA về cuối cũng chính là các bước của K-Means, khác biệt nằm ở chỗ nó tự chọn được số cụm.", gap=18))

# 9 - histogram
S.append(slide("histogram", head("Phân tích histogram", "Mỗi cụm chiếm một dải mức xám") +
    img(R / "histogram_anhcam.png", "Histogram mức xám ảnh cam tô màu theo 8 cụm của ISODATA và K-Means", f"width:1664px;height:530px;{FIG}") + f'''
<div class="row" style="gap:28px">
<p class="note">Histogram mức xám tô theo màu tâm cụm. Ảnh cam gần như một sắc xanh vàng, nên các cụm ISODATA xếp thành những dải sáng liền nhau, ít chồng lấn.</p>
<p class="note">K-Means có một cụm vàng chồng lên dải khoảng 140–180: cụm đó khác về sắc màu chứ không khác về độ sáng. Histogram một kênh không thấy được khác biệt sắc màu.</p>
</div>''',
    "Để phân tích các cụm bằng histogram, nhóm vẽ histogram mức xám của ảnh, mỗi cột được tô theo màu tâm cụm của các điểm ảnh. "
    "Với ảnh cam, ISODATA chia ảnh thành các dải sáng liền nhau từ tối đến sáng. K-Means có một cụm màu vàng nằm chồng lên dải giữa, "
    "tức là cụm đó khác về sắc màu chứ không khác về độ sáng. Điều này cho thấy histogram mức xám giải thích được phần độ sáng, còn khác biệt về màu phải xem thêm histogram từng kênh màu, "
    "nhóm sẽ bổ sung ở báo cáo cuối kỳ.", gap=24))

# 10 - bảng TN1
def f(x, n=2):
    return f"{float(x):.{n}f}".replace(".", ",")


dong = ""
for k in ["anhcam", "anhconduong", "anhgiochuoi", "coffee", "chelsea", "astronaut", "tong_hop"]:
    d = TN1[k]
    kk = f(d["K_tb"], 0) if d["K_min"] == d["K_max"] else f"{d['K_min']}–{d['K_max']}"
    ten = {"anhcam": "Cam", "anhconduong": "Con đường", "anhgiochuoi": "Giỏ chuối", "coffee": "Coffee",
           "chelsea": "Chelsea", "astronaut": "Astronaut", "tong_hop": "Tổng hợp"}[k]
    dong += (f"<tr><td>{ten}</td><td>{kk}</td><td>{f(d['iso_psnr'])}</td><td>{f(d['km_psnr'])}</td>"
             f"<td>{f(d['iso_db'], 3)}</td><td>{f(d['km_db'], 3)}</td><td>{f(d['iso_sil'], 3)}</td><td>{f(d['km_sil'], 3)}</td>"
             f"<td>{f(d['iso_tg'])}</td><td>{f(d['km_tg'])}</td></tr>")
th = TN1["tong_hop"]
S.append(slide("bang", head("Kết quả", "So sánh trên 7 ảnh, trung bình 5 lần chạy") + f'''
<table class="spec num-t">
<tr><th rowspan="2">Ảnh</th><th rowspan="2">K*</th><th colspan="2">PSNR (dB) ↑</th><th colspan="2">Davies–Bouldin ↓</th><th colspan="2">Silhouette ↑</th><th colspan="2">Thời gian (s)</th></tr>
<tr><th>ISODATA</th><th>K-Means</th><th>ISODATA</th><th>K-Means</th><th>ISODATA</th><th>K-Means</th><th>ISODATA</th><th>K-Means</th></tr>
{dong}</table>
<div class="row" style="gap:28px">
<p class="note">Ảnh tự nhiên: cùng số cụm thì chất lượng gần như ngang nhau (PSNR lệch ≤ 0,2 dB). ISODATA chậm hơn {CHAM} lần vì phải tách, gộp nhiều vòng.</p>
<p class="note">Ảnh tổng hợp: ISODATA đúng {f(float(th['iso_acc']) * 100, 1)}% ở cả 5 lần chạy; K-Means dù biết đúng k = 5 vẫn kẹt cực tiểu cục bộ 2/5 lần, trung bình {f(float(th['km_acc']) * 100, 1)}%.</p>
</div>''',
    "Bảng này là trung bình năm lần chạy trên bảy ảnh. Trên ảnh tự nhiên, khi cùng số cụm thì PSNR, Davies-Bouldin và Silhouette của hai thuật toán gần như bằng nhau, "
    f"chênh lệch PSNR không quá 0,2 dB. ISODATA chậm hơn {CHAM} lần vì phải chạy nhiều vòng tách gộp, nhưng bù lại không phải chạy thử nhiều giá trị k. "
    "Trên ảnh tổng hợp có nhãn, ISODATA đúng 99,8 phần trăm ở cả năm lần chạy, còn K-Means dù được cho đúng k bằng 5 vẫn có hai trong năm lần bị kẹt ở cực tiểu cục bộ, chỉ đúng 60 và 89 phần trăm, "
    "trung bình chỉ 89,8 phần trăm. Tức là ISODATA ổn định hơn với cách khởi tạo.", gap=24))

# 11 - ảnh có nhãn
S.append(slide("co-nhan", head("Thực nghiệm trên ảnh có nhãn", "ISODATA tìm đúng 5 vùng, K-Means phụ thuộc k đoán trước") + f'''
<div class="row" style="gap:36px;align-items:center">
{img(R / "tn4_anh_tong_hop.png", "Ảnh tổng hợp 5 vùng: ISODATA khởi tạo 2 hoặc 12 tâm đều ra 5 cụm đúng 99,8%; K-Means k=3 đúng 83,7%, k=5 đúng 99,8%, k=8 đúng 55,2%", f"width:1090px;height:500px;{FIG}")}
{rules("Mỗi màu là một cụm", [
    "<b>ISODATA</b>: khởi tạo 2 hay 12 tâm đều về đúng <b>5 cụm</b>, đúng 99,8% điểm ảnh",
    "<b>K-Means k = 5</b> (đoán đúng): 99,8% ở 3/5 lần; 2/5 lần kẹt cực tiểu cục bộ (60,3%, 88,9%)",
    "<b>K-Means k = 3</b> (thiếu cụm): gộp nhầm vùng, còn 83,7%",
    "<b>K-Means k = 8</b> (thừa cụm): xé nền nhiễu thành nhiều cụm lốm đốm, còn 55,2%"], w=540)}
</div>''',
    "Trên ảnh tổng hợp có năm vùng, mỗi màu trong hình là một cụm. ISODATA khởi tạo hai tâm hay mười hai tâm đều hội tụ về đúng năm cụm, đúng 99,8 phần trăm điểm ảnh. "
    "K-Means chỉ đúng khi ta đoán đúng k bằng 5, và kể cả khi đoán đúng vẫn có hai trong năm lần khởi tạo bị kẹt. Với k bằng 3 nó gộp nhầm các vùng, còn 83,7 phần trăm; "
    "với k bằng 8 nó xé vùng nền nhiễu thành nhiều cụm lốm đốm, chỉ còn 55,2 phần trăm. Đây là ưu điểm chính của ISODATA.", gap=28))

# 12 - tham số
S.append(slide("tham-so", head("Ảnh hưởng tham số", "Số cụm do ngưỡng tách θ<sub>S</sub> quyết định") +
    img(R / "tn3_nguong.png", "Số cụm K* và PSNR theo ngưỡng tách theta S từ 15 đến 40", f"width:1664px;height:520px;{FIG}") + f'''
<div class="row" style="gap:28px">
<p class="note">θ<sub>S</sub> nhỏ → tách nhiều → nhiều cụm, PSNR cao. θ<sub>S</sub> lớn → ít cụm. Ảnh tổng hợp giữ đúng 5 cụm với mọi θ<sub>S</sub> từ 20 đến 40.</p>
<p class="note">Ảnh tự nhiên không có “số cụm đúng”: thay vì đoán k, ta chọn θ<sub>S</sub> là độ lệch màu chấp nhận được trong một cụm, đơn vị mức màu 0–255.</p>
</div>''',
    "Thực nghiệm này thay ngưỡng tách theta S từ 15 đến 40. Theta S càng nhỏ thì cụm càng bị tách nhiều, số cụm tăng và PSNR cao hơn. "
    "Ảnh tổng hợp giữ đúng năm cụm với mọi theta S từ 20 trở lên, nghĩa là khi dữ liệu có cụm rõ ràng thì kết quả không nhạy với tham số. "
    "Với ảnh tự nhiên không có số cụm đúng, ISODATA chuyển việc đoán k thành chọn theta S, là độ lệch màu chấp nhận được trong một cụm, dễ giải thích hơn.", gap=24))

# 13 - hạn chế
S.append(slide("han-che", head("Nhận xét sơ bộ", "Ưu điểm và hạn chế đã thấy") + f'''
<div class="row" style="gap:40px;align-items:center">
{img(R / "tn2_k_khoi_tao.png", "Số cụm cuối theo số tâm khởi tạo: ảnh tổng hợp luôn 5; ảnh tự nhiên ổn định khi khởi tạo ít, tăng khi khởi tạo 8 tâm trở lên", f"width:880px;height:540px;{FIG}")}
<div style="display:flex;flex-direction:column;gap:20px;flex:1">
{rules("Ưu điểm", ["Tự tìm số cụm, không cần đoán k", "Ổn định giữa các lần khởi tạo (độ lệch PSNR ≈ 0)", "Tham số có nghĩa vật lý: độ lệch màu, khoảng cách màu"], w=700)}
{rules("Hạn chế", ["Khởi tạo nhiều tâm (≥ 8) trên ảnh tự nhiên: gộp không kịp, giữ nhiều cụm", f"Chậm hơn K-Means {CHAM} lần", "Nhiều tham số hơn: θ<sub>N</sub>, θ<sub>S</sub>, θ<sub>C</sub>, L"], w=700)}
</div></div>''',
    "Tổng kết sơ bộ. Ưu điểm của ISODATA: tự tìm số cụm, ổn định giữa các lần khởi tạo, tham số có ý nghĩa về màu sắc. "
    "Hạn chế nhóm đã thấy qua biểu đồ bên trái: trên ảnh tổng hợp, khởi tạo bao nhiêu tâm cũng về năm cụm; nhưng trên ảnh tự nhiên nếu khởi tạo từ tám tâm trở lên thì "
    "bước gộp, mỗi vòng chỉ gộp tối đa hai cặp và chỉ khi tâm thật gần, không kịp giảm số cụm. Ngoài ra ISODATA chậm hơn K-Means và nhiều tham số hơn. "
    "Nửa sau kỳ nhóm sẽ thử cải tiến bước gộp.", gap=28))

# 14 - kế hoạch
S.append(slide("ke-hoach", head("Kế hoạch", "Đã làm và việc tiếp theo đến cuối kỳ", True) + '''
<div class="row" style="gap:40px;align-items:flex-start">
<table class="plan" style="flex:1">
<tr><th>Đã làm ✓</th></tr>
<tr><td>Cài đặt ISODATA và K-Means bằng NumPy</td></tr>
<tr><td>Histogram phân tích cụm</td></tr>
<tr><td>4 thực nghiệm trên 7 ảnh, có ảnh nhãn chuẩn</td></tr>
<tr><td>Hàm tự kiểm thuật toán</td></tr>
</table>
<table class="plan" style="flex:1.3">
<tr><th>Tiếp theo</th></tr>
<tr><td>Thêm ảnh thật có nhãn (bộ BSDS500) để đo độ chính xác</td></tr>
<tr><td>Thử không gian màu Lab / HSV, thêm toạ độ điểm ảnh</td></tr>
<tr><td>Cải tiến bước gộp khi khởi tạo nhiều tâm</td></tr>
<tr><td>Viết báo cáo 20–50 trang, đẩy mã lên GitHub, phiếu đánh giá</td></tr>
</table></div>''',
    "Đến giữa kỳ nhóm đã cài đặt xong hai thuật toán, phần phân tích histogram và bốn thực nghiệm. "
    "Nửa sau kỳ nhóm sẽ thêm ảnh thật có nhãn chuẩn từ bộ BSDS500 để đo độ chính xác trên ảnh tự nhiên, thử không gian màu Lab và HSV, "
    "cải tiến bước gộp, rồi viết báo cáo theo mẫu của đề và đẩy mã nguồn lên GitHub. Nhóm em xin cảm ơn thầy và các bạn, xin nhận câu hỏi.", dark=True))

CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:#0B1626;height:100%}}
body{{font-family:'Be Vietnam Pro',Arial,sans-serif;overflow:hidden}}
#deck{{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center center}}
section{{position:absolute;inset:0;padding:80px 128px;display:none;flex-direction:column;justify-content:center}}
section.on{{display:flex}}
aside{{display:none}}
.hd{{display:flex;flex-direction:column;gap:12px}}
.kick{{font-size:28px;font-weight:600}}
h1{{font-size:88px;font-weight:700;line-height:1.05;color:{PAPER}}}
h2{{font-size:54px;font-weight:700;line-height:1.12}}
h3{{font-size:32px;font-weight:700;line-height:1.25}}
.row{{display:flex;flex-direction:row;gap:24px;align-items:stretch}}
.card{{flex:1;display:flex;flex-direction:column;gap:16px;padding:36px;border-radius:16px}}
.card p{{font-size:27px;line-height:1.45}}
.card ul{{font-size:28px;line-height:1.5;color:{INK};padding-left:32px;display:flex;flex-direction:column;gap:8px}}
.rules{{display:flex;flex-direction:column;gap:14px;padding:32px;border-radius:16px;background:#FBFCFE;border-left:8px solid {BLUE}}}
.rules h3{{color:{INK}}}
.rules ul{{font-size:25px;line-height:1.45;color:{INK};padding-left:28px;display:flex;flex-direction:column;gap:8px}}
.num{{font-size:48px !important;font-weight:700;line-height:1}}
.quote{{font-size:30px;line-height:1.5;color:{INK};font-style:italic;background:#FBFCFE;border-left:8px solid {ORANGE};padding:24px 32px;border-radius:12px}}
.note{{flex:1;font-size:25px;line-height:1.45;color:{INK};background:#FBFCFE;border-left:8px solid {BLUE};padding:20px 26px;border-radius:12px}}
table{{border-collapse:collapse;width:100%}}
.spec th,.spec td{{font-size:25px;line-height:1.4;padding:13px 18px;border-bottom:2px solid #D5DEEC;text-align:left;vertical-align:top;color:{INK}}}
.spec th{{color:{BLUE};font-weight:700}}
.spec tr:first-child th{{border-bottom:3px solid {BLUE}}}
.num-t td,.num-t th{{text-align:center;font-size:24px;padding:10px 12px;font-variant-numeric:tabular-nums}}
.num-t td:first-child{{text-align:left;font-weight:600}}
.plan th,.plan td{{font-size:29px;line-height:1.4;padding:16px 12px 16px 0;text-align:left;vertical-align:top;color:{PAPER};border-bottom:1px solid #2C4A72}}
.plan th{{color:{ORANGE}}}
.sub{{font-size:.8em;color:#9FB2CC;font-weight:400}}
.flow{{display:flex;align-items:stretch;gap:10px}}
.step{{flex:1;display:flex;flex-direction:column;gap:8px;background:#FBFCFE;border-top:6px solid {BLUE};border-radius:12px;padding:18px 18px;font-size:23px;line-height:1.35;color:{INK}}}
.step b{{color:{BLUE};font-size:30px}}
.step .sub{{color:{MUTE}}}
.arrow{{align-self:center;font-size:34px;color:{BLUE}}}
pre.code{{font-variant-ligatures:none;flex:1;margin:0;font-family:'JetBrains Mono',monospace;font-size:21px;line-height:1.5;background:#0F2140;color:#E3EAF5;padding:28px 32px;border-radius:16px;white-space:pre;overflow:hidden}}
code{{font-variant-ligatures:none;font-family:'JetBrains Mono',monospace;font-size:.85em;background:#E3EAF5;padding:2px 8px;border-radius:6px}}
figure{{display:flex;flex-direction:column;gap:14px}}
figcaption{{font-size:24px;color:{MUTE};font-weight:500}}
#bar{{position:fixed;left:0;right:0;bottom:0;display:flex;justify-content:space-between;align-items:center;padding:8px 16px;font:14px/1.4 'Be Vietnam Pro',Arial,sans-serif;color:#9FB2CC;background:rgba(11,22,38,.85)}}
#bar button{{font:inherit;color:#fff;background:#2454B8;border:0;border-radius:6px;padding:6px 12px;cursor:pointer;margin-left:6px}}
#notes{{position:fixed;left:16px;right:16px;bottom:48px;max-height:32vh;overflow:auto;background:#FBFCFE;color:#142B4B;border-radius:10px;padding:14px 18px;font:18px/1.55 'Be Vietnam Pro',Arial,sans-serif;display:none;box-shadow:0 8px 32px rgba(0,0,0,.4)}}
@media print{{
  @page{{size:1920px 1080px;margin:0}}
  html,body{{background:none;overflow:visible;height:auto}}
  #deck{{position:static;transform:none!important;width:1920px;height:auto}}
  section{{position:relative;display:flex!important;width:1920px;height:1080px;break-after:page}}
  #bar,#notes{{display:none!important}}
}}
"""

JS = """
const S=[...document.querySelectorAll('section')],D=document.getElementById('deck'),N=document.getElementById('notes'),P=document.getElementById('pos');
let i=0;try{i=Math.min(S.length-1,+(location.hash.slice(1)||0))}catch(e){}
function fit(){const k=Math.min(innerWidth/1920,(innerHeight-40)/1080);D.style.transform=`translate(-50%,calc(-50% - 20px)) scale(${k})`}
function go(n){i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,j)=>s.classList.toggle('on',j===i));P.textContent=(i+1)+' / '+S.length;N.textContent=S[i].querySelector('aside').textContent;history.replaceState(null,'','#'+i)}
addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();go(i+1)}else if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();go(i-1)}else if(e.key==='n'||e.key==='N'){N.style.display=N.style.display==='block'?'none':'block'}else if(e.key==='f'||e.key==='F'){document.documentElement.requestFullscreen?.()}});
document.getElementById('prev').onclick=()=>go(i-1);document.getElementById('next').onclick=()=>go(i+1);
document.getElementById('nt').onclick=()=>{N.style.display=N.style.display==='block'?'none':'block'};
document.getElementById('fs').onclick=()=>document.documentElement.requestFullscreen?.();
let x0=null;addEventListener('touchstart',e=>x0=e.touches[0].clientX);addEventListener('touchend',e=>{if(x0===null)return;const d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>50)go(i+(d<0?1:-1));x0=null});
addEventListener('resize',fit);fit();go(i);
"""

page = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nhóm 32 · Đề 28 ISODATA</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<div id="deck">{''.join(S)}</div>
<div id="notes"></div>
<div id="bar"><span>Nhóm 32 · Đề 28 · ←/→ chuyển slide · N lời nói · F toàn màn hình</span><span><span id="pos"></span>
<button id="prev">←</button><button id="next">→</button><button id="nt">Lời nói</button><button id="fs">Toàn màn hình</button></span></div>
<script>{JS}</script></body></html>"""
OUT = GOC / "slide" / "Nhom32_De28_ISODATA_TienDo.html"
OUT.write_text(page)
import re  # noqa: E402
(GOC / "slide" / "loi_noi.json").write_text(json.dumps([html.unescape(n) for n in re.findall(r"<aside>(.*?)</aside>", page, re.S)], ensure_ascii=False, indent=1))
print("slides:", len(S), "bytes:", len(page))
