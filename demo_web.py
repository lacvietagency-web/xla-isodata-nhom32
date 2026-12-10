"""Demo trực tiếp Đề 28 – Phân cụm ảnh bằng ISODATA, so sánh K-Means.

Chạy:  .venv/bin/python demo_web.py   (hoặc trên Windows: py demo_web.py)
Mở:    http://127.0.0.1:8765          (trang "Kịch bản trình bày" ở /kich-ban)
Thuật toán dùng đúng isodata.py của bài; trang web chỉ là giao diện.
"""
import base64
import csv
import html
import io
import json
import os
import shutil
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from isodata import davies_bouldin, isodata, kmeans, mse_psnr, silhouette  # noqa: E402
from thuc_nghiem import anh_tong_hop, do_chinh_xac, thu_nho  # noqa: E402

GOC = os.path.dirname(os.path.abspath(__file__))
os.chdir(GOC)
PORT = int(os.environ.get("PORT", "8765"))


def tap_anh():
    ds = {"tong_hop": ("Ảnh tổng hợp 5 vùng (có nhãn chuẩn)", None)}
    for f in sorted(f for f in os.listdir("data") if os.path.isfile(os.path.join("data", f))):  # bỏ thư mục data/bsds500 của TN5
        ten = os.path.splitext(f)[0]
        ds[ten] = ({"anhcam": "Ảnh cam", "anhconduong": "Ảnh con đường",
                    "anhgiochuoi": "Ảnh giỏ chuối"}.get(ten, f), os.path.join("data", f))
    try:  # ảnh mẫu của scikit-image (nếu có cài)
        from skimage import data as skd
        for ten in ("coffee", "chelsea", "astronaut"):
            ds[ten] = (f"{ten.capitalize()} (ảnh mẫu scikit-image)", getattr(skd, ten))
    except ImportError:
        pass
    return ds


ANH = tap_anh()
NHAN_CHUAN = anh_tong_hop()[1]


def doc_anh(ma, du_lieu_tai_len=None):
    if du_lieu_tai_len:
        raw = base64.b64decode(du_lieu_tai_len.split(",", 1)[-1])
        im = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        if im is None:
            raise ValueError("Không đọc được ảnh tải lên")
        return thu_nho(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    if ma == "tong_hop":
        return anh_tong_hop()[0]
    nguon = ANH[ma][1]
    if callable(nguon):
        return thu_nho(nguon())
    return thu_nho(cv2.cvtColor(cv2.imread(nguon), cv2.COLOR_BGR2RGB))


def png(im_rgb):
    ok, buf = cv2.imencode(".png", cv2.cvtColor(im_rgb, cv2.COLOR_RGB2BGR))
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode()


def hinh_mpl(fig):
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def ve_histogram(X, r_iso, r_km):
    xam = X @ np.array([0.299, 0.587, 0.114])
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.1), sharey=True)
    for a, r, ten in [(ax[0], r_iso, "ISODATA"), (ax[1], r_km, "K-Means")]:
        thu_tu = np.argsort(r["tam"] @ np.array([0.299, 0.587, 0.114]))
        a.hist([xam[r["nhan"] == j] for j in thu_tu], bins=64, range=(0, 255), stacked=True,
               color=[np.clip(r["tam"][j], 0, 255) / 255 for j in thu_tu], edgecolor="none")
        a.set_title(f"{ten}: histogram mức xám theo {len(r['tam'])} cụm", fontsize=10)
        a.set_xlabel("mức xám")
    ax[0].set_ylabel("số điểm ảnh")
    fig.tight_layout()
    return hinh_mpl(fig)


def ve_hoi_tu(r_iso):
    ls = r_iso["lich_su"]
    fig, a1 = plt.subplots(figsize=(6, 2.8))
    a1.plot([h["vong"] for h in ls], [h["K"] for h in ls], "o-", color="#2454B8")
    a1.set_xlabel("vòng ISODATA")
    a1.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    a1.set_ylabel("số cụm", color="#2454B8")
    a2 = a1.twinx()
    a2.plot([h["vong"] for h in ls], [h["sse"] / 1e6 for h in ls], "s--", color="#C0392B")
    a2.set_ylabel("SSE (triệu)", color="#C0392B")
    fig.tight_layout()
    return hinh_mpl(fig)


def chay(p):
    p = {k: v for k, v in p.items() if v not in ("", None)}  # ô bỏ trống thì dùng giá trị mặc định
    im = doc_anh(p.get("anh", "tong_hop"), p.get("tai_len"))
    X = im.reshape(-1, 3).astype(np.float64)
    if len(X) < 20:
        raise ValueError("Ảnh quá nhỏ, cần ít nhất 20 điểm ảnh")
    ts = float(p.get("theta_s", 25))
    r_iso = isodata(X, K=int(p.get("K", 6)), k_init=int(p.get("k_init", 4)), theta_n=float(p.get("theta_n", 1)) / 100,
                    theta_s=ts, theta_c=float(p.get("theta_c", ts + 5)), L=int(p.get("L", 2)), seed=int(p.get("seed", 0)))
    k_km = int(p.get("k_km") or len(r_iso["tam"]))
    r_km = kmeans(X, k_km, seed=int(p.get("seed", 0)))

    def tron(v, n):  # 1 cụm thì DB, Silhouette là NaN; tách hoàn hảo thì PSNR vô cùng; JSON của trình duyệt không nhận
        return round(v, n) if np.isfinite(v) else None

    def chi_so(r):
        d = dict(K=len(r["tam"]), psnr=tron(mse_psnr(X, r["nhan"], r["tam"])[1], 2),
                 db=tron(davies_bouldin(X, r["nhan"], r["tam"]), 3), sil=tron(silhouette(X, r["nhan"]), 3),
                 vong=r["so_vong"], tg=round(r["thoi_gian"], 2))
        if p.get("anh") == "tong_hop" and not p.get("tai_len"):
            d["acc"] = round(do_chinh_xac(NHAN_CHUAN, r["nhan"].reshape(NHAN_CHUAN.shape)) * 100, 1)
        return d

    bang_mau = (plt.get_cmap("tab20")(np.arange(20))[:, :3] * 255).astype(np.uint8)

    def anh_cum(r):
        if p.get("mau_nhan"):  # mỗi cụm một màu riêng để thấy rõ cụm bị tách/gộp
            return bang_mau[r["nhan"] % 20].reshape(im.shape)
        return np.clip(r["tam"][r["nhan"]], 0, 255).astype(np.uint8).reshape(im.shape)

    ten_sk = {"tach": "tách", "gop": "gộp", "loai": "loại"}
    return {
        "kich_thuoc": f"{im.shape[1]}×{im.shape[0]} px ({X.shape[0]:,} điểm ảnh)".replace(",", "."),
        "goc": png(im), "iso": png(anh_cum(r_iso)), "km": png(anh_cum(r_km)),
        "hist": ve_histogram(X, r_iso, r_km), "hoi_tu": ve_hoi_tu(r_iso),
        "chi_so_iso": chi_so(r_iso), "chi_so_km": chi_so(r_km),
        "lich_su": [{"vong": h["vong"], "K": h["K"], "sse": round(h["sse"] / 1e6, 2),
                     "su_kien": ", ".join(f"{ten_sk[k]} {n} cụm" for k, n in h["su_kien"]) or "không"} for h in r_iso["lich_su"]],
        "cum": [{"mau": "#%02x%02x%02x" % tuple(int(v) for v in np.clip(c, 0, 255)),
                 "rgb": [int(v) for v in np.clip(c, 0, 255)], "ti_le": round(float((r_iso["nhan"] == j).mean()) * 100, 1)}
                for j, c in enumerate(r_iso["tam"])],
    }


def kich_ban_html():
    if os.path.exists(KB):  # bản HTML dựng sẵn, máy không có pandoc vẫn xem đẹp
        return f'<iframe src="/tep/{KB}" style="width:100%;height:84vh;border:0;border-radius:10px;background:#fff"></iframe>'
    md = open("GIOI_THIEU.md", encoding="utf-8").read()
    pandoc = shutil.which("pandoc") or "/opt/lucifer-agent/venv/lib/python3.12/site-packages/pypandoc/files/pandoc"
    try:
        return '<article class="kb">' + subprocess.run([pandoc, "-f", "markdown", "-t", "html"], input=md, capture_output=True,
                                                     text=True, timeout=20, check=True).stdout + "</article>"
    except Exception:
        return '<article class="kb"><pre>' + html.escape(md) + "</pre></article>"


KB = "KichBan_TrinhBay_Nhom32_De28.html"
TABS = [("/", "Chạy thử 1 ảnh"), ("/hang-loat", "Chạy 60 ảnh (TN5)"), ("/thuc-nghiem", "Thực nghiệm 1 đến 4"),
        ("/kich-ban", "Kịch bản trình bày")]
TN = {"tn5": ("thuc_nghiem_hang_loat.py", 61), "tn14": ("thuc_nghiem.py", 19)}  # tệp chạy, số dòng in ra (để tính %)
DANG_CHAY = {}


def trang(than, duong):
    nav = "".join(f'<a class="{"on" if d == duong else ""}" href="{d}">{t}</a>' for d, t in TABS)
    return KHUNG.replace("{{NAV}}", nav).replace("{{THAN}}", than)


def chay_tn(ma):
    p = DANG_CHAY.get(ma)
    if p and p.poll() is None:
        return
    log = open(f"results/{ma}_chay.log", "w", encoding="utf-8")
    DANG_CHAY[ma] = subprocess.Popen([sys.executable, TN[ma][0]], stdout=log, stderr=subprocess.STDOUT,
                                     env={**os.environ, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1", "MPLBACKEND": "Agg"})


def tien_do(ma):
    p, f = DANG_CHAY.get(ma), f"results/{ma}_chay.log"
    dong = open(f, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(f) else []
    so = sum(1 for d in dong if d.startswith(("that ", "tong_hop ", "TN", "Xong")))
    return {"chay": bool(p and p.poll() is None), "ma_thoat": p.poll() if p else None,
            "pt": min(99, round(so * 100 / TN[ma][1])), "cuoi": dong[-12:]}


def hinh(f, chu=""):
    v = int(os.path.getmtime(f"results/{f}")) if os.path.exists(f"results/{f}") else 0
    return f'<figure style="margin:0 0 18px"><img class="full" src="/tep/results/{f}?v={v}"><figcaption>{chu}</figcaption></figure>'


def nut_chay(ma, chu):
    return (f'<div class="card" style="margin-bottom:16px"><button id="nut" style="width:auto;padding:10px 22px;margin:0" '
            f'onclick="chayTN(\'{ma}\')">{chu}</button> <span id="tdo" class="hint"></span><pre id="log" class="hint" '
            f'style="white-space:pre-wrap;margin:8px 0 0"></pre></div>' + JS_TN.replace("{{MA}}", ma))


def trang_tn5():
    that = list(csv.DictReader(open("results/hang_loat/tn5_anh_that.csv", encoding="utf-8")))
    th = list(csv.DictReader(open("results/hang_loat/tn5_tong_hop.csv", encoding="utf-8")))
    f = lambda r, k: float(r[k])  # noqa: E731
    lech = sum(abs(f(r, "iso_psnr") - f(r, "km_psnr")) <= 0.2 for r in that)
    ks = [int(r["K_seed0"]) for r in that]
    ti_le = np.mean([f(r, "iso_tg") / f(r, "km_tg") for r in that])
    dung_k = sum(r["K_iso"] == r["K_dung"] for r in th)
    km99 = sum(f(r, "acc_km_dung") >= 0.99 for r in th)
    km5 = sum(f(r, "acc_km_doan") >= 0.99 for r in th)
    acc = np.mean([f(r, "acc_iso") for r in th]) * 100
    so = lambda x, n=2: f"{round(x, n) + 0.0:.{n}f}".replace(".", ",")  # noqa: E731  (+0.0 bỏ dấu -0,00)
    tom_tat = f"""<div class="card" style="margin-bottom:16px"><h3>Tóm tắt kết quả 60 ảnh (mỗi ảnh chạy 5 lần)</h3><table>
<tr><th style="text-align:left">Ảnh thật (30 ảnh, không có đáp án)</th><th style="text-align:left">Ảnh tổng hợp (30 ảnh, có đáp án, 3 đến 7 vùng)</th></tr>
<tr><td style="text-align:left">ISODATA tự chọn số cụm từ {min(ks)} đến {max(ks)} tùy ảnh</td><td style="text-align:left">ISODATA tìm đúng số vùng {dung_k}/{len(th)} lần, đúng trung bình {so(acc)}%</td></tr>
<tr><td style="text-align:left">Cùng số cụm: {lech}/{len(that)} ảnh PSNR lệch không quá 0,2 dB, nhìn gần như giống nhau</td><td style="text-align:left">K-Means cho đúng số vùng: chỉ {km99}/{len(th)} lần đạt từ 99% trở lên</td></tr>
<tr><td style="text-align:left">ISODATA chậm hơn K-Means trung bình {so(ti_le)} lần</td><td style="text-align:left">K-Means cùng k = 5 cho mọi ảnh: {km5}/{len(th)} lần đạt từ 99%</td></tr></table></div>"""
    bang = "".join(f"<tr><td style='text-align:left'>{r['anh']}</td><td>{r['K_seed0']}</td><td>{so(f(r, 'iso_psnr'))}</td>"
                   f"<td>{so(f(r, 'km_psnr'))}</td><td>{so(f(r, 'iso_psnr') - f(r, 'km_psnr'))}</td>"
                   f"<td>{so(f(r, 'iso_tg'))}</td><td>{so(f(r, 'km_tg'))}</td></tr>" for r in that)
    hinh_tn5 = hinh("hang_loat/tn5_tong_ket.png", "Tổng hợp kết quả 60 ảnh")
    hinh_tn5 += "".join(hinh(f"hang_loat/tn5_luoi_that_{i}.png", f"Ảnh thật {10 * i - 9} đến {10 * i}: ảnh gốc, K-Means, ISODATA") for i in (1, 2, 3))
    hinh_tn5 += "".join(hinh(f"hang_loat/tn5_luoi_tong_hop_{i}.png", f"Ảnh tổng hợp {10 * i - 9} đến {10 * i}") for i in (1, 2, 3))
    return (nut_chay("tn5", "Chạy lại 60 ảnh (khoảng 3 đến 5 phút)") + tom_tat
            + f'<div class="grid2"><div class="card">{hinh_tn5}</div><div class="card"><h3>Từng ảnh thật (seed 0)</h3><table>'
            '<tr><th style="text-align:left">Ảnh</th><th>K*</th><th>PSNR ISODATA</th><th>PSNR K-Means</th><th>Chênh</th>'
            f'<th>Thời gian ISO (s)</th><th>Thời gian KM (s)</th></tr>{bang}</table></div></div>')


def trang_tn14():
    ten = {"anhcam": "Ảnh cam", "anhconduong": "Ảnh con đường", "anhgiochuoi": "Ảnh giỏ chuối", "coffee": "Coffee",
           "chelsea": "Chelsea", "astronaut": "Astronaut", "tong_hop": "Ảnh tổng hợp 5 vùng"}
    tn1 = "".join(hinh(f"phan_cum_{k}.png", f"TN1, {v}: ảnh gốc, K-Means, ISODATA") for k, v in ten.items())
    phu = "".join(hinh(f"histogram_{k}.png", f"Histogram mức xám theo cụm, {v}") + hinh(f"hoi_tu_{k}.png", f"Hội tụ ISODATA, {v}")
                  for k, v in ten.items())
    return (nut_chay("tn14", "Chạy lại thực nghiệm 1 đến 4 (khoảng 1 phút)")
            + '<div class="grid2"><div class="card"><h3>TN1: so sánh ISODATA và K-Means cùng số cụm</h3>' + tn1 + "</div>"
            + '<div class="card"><h3>TN2: số tâm khởi tạo</h3>' + hinh("tn2_k_khoi_tao.png")
            + "<h3>TN3: ngưỡng tách θS</h3>" + hinh("tn3_nguong.png")
            + "<h3>TN4: ảnh tổng hợp có nhãn chuẩn</h3>" + hinh("tn4_anh_tong_hop.png")
            + "<h3>Histogram và hội tụ</h3>" + phu + "</div></div>")


JS_TN = """<script>
const $=id=>document.getElementById(id);let batDau=false;
async function chayTN(ma){batDau=true;$('nut').disabled=true;await fetch('/chay-tn/'+ma,{method:'POST'});theoDoi(ma)}
async function theoDoi(ma){const d=await (await fetch('/tien-do/'+ma)).json();$('log').textContent=d.cuoi.join('\\n');
if(d.chay){$('nut').disabled=true;$('tdo').textContent='Đang chạy: '+d.pt+'%';setTimeout(()=>theoDoi(ma),1500);return}
$('nut').disabled=false;
if(d.ma_thoat===0){$('tdo').textContent='Đã chạy xong.';if(batDau)location.reload()}
else if(d.ma_thoat!==null){$('tdo').textContent='Có lỗi, xem nhật ký bên dưới.'}}
theoDoi('{{MA}}');
</script>"""


class H(BaseHTTPRequestHandler):
    def _gui(self, ma, loai, noi_dung):
        b = noi_dung.encode() if isinstance(noi_dung, str) else noi_dung
        self.send_response(ma)
        self.send_header("Content-Type", loai)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        duong = urllib.parse.unquote(urllib.parse.urlparse(self.path).path)
        html_ = "text/html; charset=utf-8"
        try:
            if duong.startswith("/tep/"):  # chỉ cho tải tệp trong results/ và kịch bản
                f = os.path.normpath(duong[5:])
                if not (f == KB or f.startswith("results" + os.sep)) or not os.path.isfile(f):
                    return self._gui(404, "text/plain", "không có")
                loai = {".png": "image/png", ".html": html_, ".csv": "text/csv; charset=utf-8"}.get(os.path.splitext(f)[1], "application/octet-stream")
                return self._gui(200, loai, open(f, "rb").read())
            if duong.startswith("/tien-do/"):
                return self._gui(200, "application/json", json.dumps(tien_do(duong[9:]), ensure_ascii=False))
            if duong == "/kich-ban":
                return self._gui(200, html_, trang(kich_ban_html(), duong))
            if duong == "/hang-loat":
                return self._gui(200, html_, trang(trang_tn5(), duong))
            if duong == "/thuc-nghiem":
                return self._gui(200, html_, trang(trang_tn14(), duong))
            lua_chon = "".join(f'<option value="{k}">{html.escape(v[0])}</option>' for k, v in ANH.items())
            self._gui(200, html_, trang(DEMO.replace("{{ANH}}", lua_chon), "/"))
        except Exception as e:
            self._gui(500, html_, trang(f'<div class="card loi">Lỗi: {html.escape(str(e))}</div>', duong))

    def do_POST(self):
        try:
            if self.path.startswith("/chay-tn/"):
                chay_tn(self.path[9:])
                return self._gui(200, "application/json", "{}")
            p = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            self._gui(200, "application/json", json.dumps(chay(p), ensure_ascii=False))
        except Exception as e:  # báo lỗi lên giao diện thay vì sập
            self._gui(400, "application/json", json.dumps({"loi": str(e)}, ensure_ascii=False))

    def log_message(self, *a):
        pass


KHUNG = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Đề 28: ISODATA</title><style>
:root{--n:#142B4B;--b:#2454B8;--g:#F2F5FB;--m:#4A5A72}
*{box-sizing:border-box}body{margin:0;font-family:"Segoe UI",Arial,sans-serif;background:var(--g);color:var(--n)}
header{background:var(--n);color:#fff;padding:14px 24px;display:flex;align-items:center;gap:24px;flex-wrap:wrap}
header h1{font-size:19px;margin:0;font-weight:600}header nav a{color:#C9D6EA;text-decoration:none;margin-right:16px;padding-bottom:4px}
header nav a.on{color:#fff;border-bottom:3px solid #F5BA6E}
main{padding:20px 24px;max-width:1400px;margin:auto}.wrap{display:grid;grid-template-columns:300px 1fr;gap:20px}
@media(max-width:900px){.wrap{grid-template-columns:1fr}}
.card{background:#fff;border-radius:10px;padding:16px 18px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
label{display:block;font-size:13px;color:var(--m);margin:10px 0 4px}select,input{width:100%;padding:7px 8px;border:1px solid #CBD3E1;border-radius:6px;font-size:14px}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
button{margin-top:14px;width:100%;padding:10px;background:var(--b);color:#fff;border:0;border-radius:7px;font-size:15px;cursor:pointer}
button:disabled{opacity:.6}.hint{font-size:12px;color:var(--m);margin-top:6px;line-height:1.45}
.anh3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.anh3 figure{margin:0}.anh3 img{width:100%;border-radius:6px;image-rendering:pixelated}
figcaption{font-size:13px;text-align:center;margin-top:4px;color:var(--m)}
table{border-collapse:collapse;width:100%;font-size:13.5px}th,td{border-bottom:1px solid #E3E8F0;padding:6px 8px;text-align:center}th{color:var(--b)}
.sw{display:inline-block;width:16px;height:16px;border-radius:3px;vertical-align:middle;border:1px solid #999;margin-right:6px}
h3{margin:0 0 10px;font-size:15px}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:1100px){.grid2{grid-template-columns:1fr}}
.full{width:100%}.loi{color:#C0392B}.kb{max-width:900px;margin:auto;background:#fff;padding:24px 34px;border-radius:10px;line-height:1.6}
.kb table{margin:10px 0}.kb td,.kb th{text-align:left;vertical-align:top}.kb code{background:#EEF2F8;padding:1px 5px;border-radius:4px}
</style></head><body><header><h1>Nhóm 32, Đề 28: Phân cụm ảnh bằng ISODATA</h1>
<nav>{{NAV}}</nav></header>
<main>{{THAN}}</main></body></html>"""

DEMO = """<div class="wrap"><div class="card"><h3>Tham số</h3>
<label>Ảnh đầu vào</label><select id="anh">{{ANH}}</select>
<label>Hoặc tải ảnh khác lên</label><input type="file" id="tep" accept="image/*">
<div class="row2"><div><label>K mong muốn</label><input id="K" type="number" value="6" min="2" max="20"></div>
<div><label>Số tâm khởi tạo</label><input id="k_init" type="number" value="4" min="1" max="20"></div></div>
<div class="row2"><div><label>θS (ngưỡng tách)</label><input id="theta_s" type="number" value="25" min="5" max="80"></div>
<div><label>θC (ngưỡng gộp)</label><input id="theta_c" type="number" value="30" min="5" max="90"></div></div>
<div class="row2"><div><label>θN (cụm tối thiểu, %)</label><input id="theta_n" type="number" value="1" step="0.5" min="0.1" max="10"></div>
<div><label>L (số cặp gộp mỗi vòng)</label><input id="L" type="number" value="2" min="1" max="5"></div></div>
<div class="row2"><div><label>k cho K-Means (trống = K*)</label><input id="k_km" type="number" min="2" max="20"></div>
<div><label>Seed khởi tạo</label><input id="seed" type="number" value="0" min="0"></div></div>
<label style="display:flex;gap:8px;align-items:center;margin-top:12px;color:#142B4B;font-size:14px"><input id="mau_nhan" type="checkbox" style="width:auto"> Tô mỗi cụm một màu</label>
<button id="nut" onclick="chay()">Chạy ISODATA và K-Means</button>
<div class="hint">Ảnh được thu nhỏ cạnh dài 320 px như trong thực nghiệm. K-Means mặc định dùng đúng số cụm K* mà ISODATA tìm được để so sánh công bằng.</div>
<div id="tt" class="hint"></div></div>
<div id="kq"><div class="card hint">Chọn ảnh và bấm “Chạy” để xem kết quả.</div></div></div>
<script>
const $=id=>document.getElementById(id);let taiLen=null;
$('tep').onchange=e=>{const f=e.target.files[0];if(!f){taiLen=null;return}const r=new FileReader();r.onload=()=>{taiLen=r.result;$('tt').textContent='Đã chọn ảnh: '+f.name};r.readAsDataURL(f)};
$('anh').onchange=()=>{taiLen=null;$('tep').value='';$('tt').textContent=''};
const so=(x)=>x==null?'-':String(x).replace('.',',');
async function chay(){const b=$('nut');b.disabled=true;b.textContent='Đang chạy…';
const p={anh:$('anh').value,tai_len:taiLen};for(const k of['K','k_init','theta_s','theta_c','theta_n','L','k_km','seed'])p[k]=$(k).value;p.mau_nhan=$('mau_nhan').checked;
try{const r=await fetch('/chay',{method:'POST',body:JSON.stringify(p)});const d=await r.json();if(d.loi){$('kq').innerHTML='<div class="card loi">Lỗi: '+d.loi+'</div>';return}ve(d)}
catch(e){$('kq').innerHTML='<div class="card loi">'+e+'</div>'}finally{b.disabled=false;b.textContent='Chạy ISODATA và K-Means'}}
function ve(d){const i=d.chi_so_iso,k=d.chi_so_km;const acc=i.acc!==undefined;
const dong=(t,a,b)=>`<tr><td style="text-align:left">${t}</td><td>${so(a)}</td><td>${so(b)}</td></tr>`;
$('kq').innerHTML=`<div class="card"><div class="anh3"><figure><img src="${d.goc}"><figcaption>Ảnh gốc, ${d.kich_thuoc}</figcaption></figure>
<figure><img src="${d.km}"><figcaption>K-Means (k = ${k.K})</figcaption></figure><figure><img src="${d.iso}"><figcaption>ISODATA tự tìm K* = ${i.K}</figcaption></figure></div></div>
<div class="grid2" style="margin-top:16px"><div class="card"><h3>Chỉ số đánh giá</h3><table><tr><th style="text-align:left">Chỉ số</th><th>ISODATA</th><th>K-Means</th></tr>
${dong('Số cụm',i.K,k.K)}${dong('PSNR (dB)',i.psnr,k.psnr)}${dong('Davies–Bouldin',i.db,k.db)}${dong('Silhouette',i.sil,k.sil)}
${acc?dong('Độ chính xác so nhãn chuẩn (%)',i.acc,k.acc):''}${dong('Số vòng lặp',i.vong,k.vong)}${dong('Thời gian (s)',i.tg,k.tg)}</table></div>
<div class="card"><h3>Các vòng ISODATA: tách / gộp / loại cụm</h3><table><tr><th>Vòng</th><th>Số cụm</th><th>SSE (triệu)</th><th>Sự kiện</th></tr>
${d.lich_su.map(h=>`<tr><td>${h.vong}</td><td>${h.K}</td><td>${so(h.sse)}</td><td>${h.su_kien}</td></tr>`).join('')}</table></div></div>
<div class="grid2" style="margin-top:16px"><div class="card"><h3>Histogram mức xám tô theo cụm</h3><img class="full" src="${d.hist}"></div>
<div class="card"><h3>Hội tụ của ISODATA</h3><img class="full" src="${d.hoi_tu}"><h3 style="margin-top:12px">Các cụm ISODATA tìm được</h3>
<table><tr><th>Cụm</th><th>Màu tâm (R, G, B)</th><th>Tỉ lệ điểm ảnh</th></tr>${d.cum.map((c,j)=>`<tr><td>${j+1}</td><td><span class="sw" style="background:${c.mau}"></span>(${c.rgb.join(', ')})</td><td>${so(c.ti_le)}%</td></tr>`).join('')}</table></div></div>`}
</script>"""

if __name__ == "__main__":
    print(f"Demo Đề 28: http://127.0.0.1:{PORT}  (Ctrl+C để dừng)")
    if "--mo" in sys.argv:  # tệp .bat truyền --mo để tự mở trình duyệt
        threading.Timer(1.5, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
