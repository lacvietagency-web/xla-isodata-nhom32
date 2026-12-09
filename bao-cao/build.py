"""Dựng báo cáo BTL đề 28 (Xử lý ảnh và thị giác máy tính, nhóm 32) → nop/28_Nhom32_BaiThi.pdf.

Chạy: /opt/lucifer-agent/venv/bin/python bao-cao/build.py   (pypandoc + playwright ở venv đó; pymupdf ở .venv của dự án)
Nguồn: bao-cao/src/*.md. Cú pháp riêng:
  **Bảng[key]: tên**  → "Bảng n.m. tên";   Bảng[key] trong câu → "Bảng n.m"
  ![Hình: tên](IMG/fig|res/x.png "key")   → "Hình n.m. tên";  [[H:key]] → "Hình n.m"
  {{CODE:tệp:dòng_đầu:dòng_cuối}}, {{GITHUB}}
"""
import base64
import json
import re
import subprocess
import unicodedata
from pathlib import Path

import pypandoc
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
PRJ = ROOT.parent
SRC, OUT, NOP = ROOT / "src", ROOT / "out", PRJ / "nop"
OUT.mkdir(exist_ok=True)
NOP.mkdir(exist_ok=True)
FITZ_PY = str(PRJ / ".venv/bin/python")
FINAL = NOP / "28_Nhom32_BaiThi.pdf"
GITHUB = "https://github.com/lacvietagency-web/xla-isodata-nhom32"
FILES = ["00_modau.md", "c1.md", "c2.md", "c3.md", "ketluan.md", "tltk.md", "phuluc.md"]
IMGS = {"IMG/fig/": ROOT / "assets/fig", "IMG/res/": ROOT / "assets/res"}
MAXH = {"luu_do_isodata.png": "20cm", "so_do_khoi.png": "13cm", "tn2_k_khoi_tao.png": "7.5cm", "tn3_nguong.png": "5.2cm", "tn4_anh_tong_hop.png": "6.5cm", "hoi_tu_astronaut": "4.6cm", "hoi_tu_": "7cm", "demo_": "7.5cm", "phan_cum_": "4.5cm", "tn5_luoi_that_2": "9.3cm", "tn5_luoi_that_3": "9.3cm", "tn5_luoi_tong_hop_2": "9.3cm", "tn5_luoi_tong_hop_3": "9.3cm"}

md = "\n\n".join((SRC / f).read_text(encoding="utf-8") for f in FILES)
md = md.replace("{{GITHUB}}", GITHUB)


def code(m):
    lines = (PRJ / m.group(1)).read_text(encoding="utf-8").split("\n")
    return "```python\n" + "\n".join(lines[int(m.group(2)) - 1:int(m.group(3))]) + "\n```"


def plain(t):
    return re.sub(r"\*\*|`|\\", "", t)


md = re.sub(r"\{\{CODE:(\S+?):(\d+):(\d+)\}\}", code, md)
md = unicodedata.normalize("NFC", md)


def esc_star(text):
    """K* → K\\* ngoài khối mã, `mã` và $toán$ (dấu * lẻ làm hỏng in đậm của markdown)."""
    res, fence = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            fence = not fence
        if not fence and not line.startswith("```"):
            parts = re.split(r"(`[^`]*`|\$\$.*?\$\$|\$[^$]*\$)", line)
            line = "".join(p if k % 2 else p.replace("K*", "K\\*") for k, p in enumerate(parts))
        res.append(line)
    return "\n".join(res)


md = esc_star(md)
md = re.sub(r"(\d)\{,\}(\d)", r"\1\\text{,}\2", md)  # 0{,}299 → không có khoảng trắng sau dấu phẩy thập phân

# ---------- đánh số mục / bảng / hình ----------
out, heads, tabs, figs, tab_key, fig_key, sec_title = [], [], [], [], {}, {}, {}
pre, numbered, cnt, tcnt, fcnt, fence = None, False, [0, 0, 0], 0, 0, False
for line in md.split("\n"):
    if line.startswith("```"):
        fence = not fence
    if fence or not line.strip():
        out.append(line)
        continue
    m = re.match(r"^(#{1,4})\s+(.*)$", line)
    if m:
        lvl, text = len(m.group(1)), m.group(2).strip()
        if lvl == 1:
            mc = re.match(r"CHƯƠNG (\d+)\.", text)
            numbered = bool(mc)
            pre = mc.group(1) if mc else {"MỞ ĐẦU": "0", "PHỤ LỤC": "PL"}.get(text)
            cnt, tcnt, fcnt = [0, 0, 0], 0, 0
            heads.append((1, text))
            out.append(line)
            continue
        if not numbered:
            heads.append((lvl, text))
            out.append(line)
            continue
        k = lvl - 2
        cnt[k] += 1
        cnt[k + 1:] = [0] * (2 - k)
        num = ".".join([pre] + [str(c) for c in cnt[:k + 1]])
        sec_title[num] = text
        heads.append((lvl, f"{num}. {text}"))
        out.append(f"{'#' * lvl} {num}. {text}")
        continue
    mt = re.match(r"^\*\*Bảng\[(\w+)\]:\s*(.+?)\*\*\s*$", line)
    if mt:
        assert pre, line
        tcnt += 1
        num = f"{pre}.{tcnt}"
        tab_key[mt.group(1)] = num
        tabs.append((num, mt.group(2)))
        out.append(f"**Bảng {num}. {mt.group(2)}**")
        continue
    mf = re.match(r'^!\[Hình:\s*(.+?)\]\((\S+?)\s+"(\w+)"\)\s*$', line)
    if mf:
        assert pre, line
        fcnt += 1
        num = f"{pre}.{fcnt}"
        fig_key[mf.group(3)] = num
        figs.append((num, mf.group(1)))
        out.append(f"![Hình {num}. {mf.group(1)}]({mf.group(2)})")
        continue
    assert not line.startswith("![") and not line.startswith("**Bảng"), "chú thích sai cú pháp: " + line
    out.append(line)
md = "\n".join(out)
md = re.sub(r"\[\[H:(\w+)\]\]", lambda m: "Hình " + fig_key[m.group(1)], md)
md = re.sub(r"Bảng\[(\w+)\]", lambda m: "Bảng " + tab_key[m.group(1)], md)
assert "[[" not in md and "Bảng[" not in md

# kiểm tham chiếu "mục X.Y": in ra để soát bằng mắt, dừng nếu mục không tồn tại
refs = sorted(set(re.findall(r"[Mm]ục ((?:\d+\.)+\d+(?:, \d+\.\d+)*)", md)))
for r in refs:
    for n in r.split(", "):
        assert n in sec_title, "mục không tồn tại: " + n
        print(f"  tham chiếu mục {n} → {sec_title[n]}")
(OUT / "bao-cao.md").write_text(md, encoding="utf-8")

# ---------- HTML ----------
frag = pypandoc.convert_text(md, "html5", format="markdown+pipe_tables+tex_math_dollars", extra_args=["--mathml", "--wrap=none"])


def inline_img(m):
    p = m.group(1)
    pre_, d = next((a, b) for a, b in IMGS.items() if p.startswith(a))
    f = d / p[len(pre_):]
    h = next((v for k, v in MAXH.items() if f.name.startswith(k)), "11cm")
    return f'style="max-height:{h}" src="data:image/png;base64,' + base64.b64encode(f.read_bytes()).decode() + '"'


frag = re.sub(r'src="(IMG/[^"]+)"', inline_img, frag)
frag = re.sub(r"<mn>(\d+)</mn><mtext>,</mtext><mn>(\d+)</mn>", r"<mn>\1,\2</mn>", frag)
frag = re.sub(r"<colgroup>.*?</colgroup>", "", frag, flags=re.S)  # để trình duyệt tự chia độ rộng cột theo nội dung
frag = re.sub(r"<pre([^>]*)>(.*?)</pre>", lambda m: f'<pre{m.group(1)} style="break-inside:auto">{m.group(2)}</pre>'
              if m.group(2).count("\n") > 8 else m.group(0), frag, flags=re.S)
frag = re.sub(r'</span>\n(?=<span id="cb)', '</span>', frag)  # mỗi dòng mã là một khối: giữ >= 4 dòng ở mỗi phía khi tách trang
frag = re.sub(r"<p><strong>(Bảng [\dPL]+\.\d+\. .*?)</strong></p>", r'<p class="cap-tb">\1</p>', frag)
frag = re.sub(r"<table(.*?)</table>", lambda m: ('<table class="nho"' if m.group(0).count("<tr") <= 6 else "<table") + m.group(1) + "</table>",
              frag, flags=re.S)  # bảng ≤ 5 dòng dữ liệu không tách trang; bảng dài tách và lặp tiêu đề
frag = re.sub(r"<p>((?:(?!</p>).){0,160}?:)</p>", r'<p class="lead">\1</p>', frag, flags=re.S)  # chỉ câu dẫn ngắn
frag = re.sub(r"<li>((?:(?!</?li[ >]).)*?)</li>", lambda m: '<li class="k">' + m.group(1) + "</li>" if len(re.sub("<[^>]+>", "", m.group(1))) < 160 else m.group(0), frag, flags=re.S)  # ý ngắn: không đứng lẻ đầu/cuối trang
frag = frag.replace('<p><math display="block"', '<p class="eq"><math display="block"')
frag = re.sub(r"<table.*?</table>", lambda m: m.group(0).replace("<table", '<table style="font-size:10pt"', 1)
              if len(re.findall(r"<th[ >]", m.group(0).split("</tr>", 1)[0])) >= 7 else m.group(0), frag, flags=re.S)

FONT = '"Times New Roman", "Liberation Serif", serif'
CSS = f"""
@page {{ size: A4; margin: 2cm 2cm 2.2cm 3cm; }}
html {{ font-family: {FONT}; font-size: 13pt; line-height: 1.5; color: #000; }}
body {{ margin: 0; }}
p {{ text-align: justify; margin: 0 0 6pt; text-indent: 1cm; }}
li p, td p, th p, figcaption p {{ text-indent: 0; }}
h1 {{ font-size: 14pt; text-align: center; text-transform: uppercase; margin: 0 0 18pt; break-before: page; line-height: 1.4; }}
h2 {{ font-size: 13pt; margin: 14pt 0 6pt; break-after: avoid; }}
h3 {{ font-size: 13pt; font-style: italic; margin: 10pt 0 4pt; break-after: avoid; }}
ul, ol {{ margin: 0 0 6pt; padding-left: 1.2cm; }} ul {{ list-style-type: "-   "; }} ul ul {{ list-style-type: "+   "; }} li {{ text-align: justify; margin: 0 0 3pt; }}
table {{ border-collapse: collapse; width: 100%; font-size: 11pt; line-height: 1.3; margin: 2pt 0 10pt; }}
thead {{ display: table-header-group; }} tr {{ break-inside: avoid; }} table.nho {{ break-inside: avoid; }} tbody tr:nth-child(-n+2):not(:last-child) {{ break-after: avoid; }} tbody tr:nth-last-child(-n+2):not(:first-child) {{ break-before: avoid; }}
.lead {{ break-after: avoid; }} .eq {{ break-inside: avoid; text-indent: 0; }} p, li {{ orphans: 3; widows: 3; }} pre {{ orphans: 5; widows: 5; }}
li.k {{ break-inside: avoid; }} li.k:first-child:not(:last-child) {{ break-after: avoid; }} li:last-child:not(:first-child) {{ break-before: avoid; }}
th, td {{ border: 1px solid #000; padding: 3pt 5pt; vertical-align: top; }} th {{ background: #eee; }}
.cap-tb {{ text-align: center; text-indent: 0; font-weight: bold; font-size: 12pt; margin: 8pt 0 3pt; break-after: avoid; }}
figure {{ margin: 8pt 0 10pt; text-align: center; break-inside: avoid; }}
figure img {{ max-width: 100%; }}
figcaption {{ font-size: 12pt; font-weight: bold; font-style: italic; margin-top: 4pt; }}
code {{ font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 10.5pt; }}
pre {{ font-family: "Liberation Mono", monospace; font-size: 8.3pt; line-height: 1.3; white-space: pre-wrap; border: 1px solid #999; padding: 6pt; break-inside: avoid; }}
pre code {{ font-size: inherit; display: block; }}
code > span[id^="cb"] {{ display: block; min-height: 1.3em; }}
code > span[id^="cb"]:nth-child(-n+3):not(:last-child) {{ break-after: avoid; }} code > span[id^="cb"]:nth-last-child(-n+3):not(:first-child) {{ break-before: avoid; }}
math {{ font-size: 13pt; }}
"""
FOOT = f'<div style="width:100%;text-align:center;font-family:{FONT};font-size:11pt;"><span class="pageNumber"></span></div>'


def html_doc(inner, extra_css=""):
    return f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><style>{CSS}{extra_css}</style></head><body>{inner}</body></html>"


def render(html, pdf, numbers):
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page()
        pg.set_content(html, wait_until="load")
        pg.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True, display_header_footer=numbers,
               header_template="<span></span>", footer_template=FOOT if numbers else "<span></span>")
        br.close()


body_html = html_doc(frag, "h1:first-of-type { break-before: auto; }")
(OUT / "body.html").write_text(body_html, encoding="utf-8")
render(body_html, OUT / "body.pdf", True)

# ---------- tìm trang của tiêu đề / bảng / hình ----------
probe = {"heads": [[h[0], plain(h[1])] for h in heads], "tabs": [[0, plain(f"Bảng {n}. {c}")] for n, c in tabs], "figs": [[0, plain(f"Hình {n}. {c}")] for n, c in figs]}
(OUT / "probe.json").write_text(json.dumps(probe, ensure_ascii=False), encoding="utf-8")
FIND = r'''
import json, re, sys, pymupdf
d = pymupdf.open(sys.argv[1]); P = json.load(open(sys.argv[2], encoding="utf-8"))
norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
pages = [norm(p.get_text()) for p in d]
lines = [[norm(l) for l in p.get_text().split("\n") if l.strip()] for p in d]
def hit(i, lvl, key):
    if lvl == 1: return pages[i].startswith(key)             # chương mới luôn sang trang
    if lvl > 1: return key in lines[i] or (len(key) >= 30 and key[:30] in pages[i])
    return key[:50] in pages[i]                             # chú thích bảng/hình: cả câu
def find(items):
    res, start = [], 0
    for lvl, it in items:
        key = norm(it)
        pg = next((i for i in range(start, len(pages)) if hit(i, lvl, key)), None)
        if pg is None: pg = -1
        else: start = pg
        res.append(pg + 1)
    return res
print(json.dumps({"n": len(pages), **{k: find(v) for k, v in P.items()}}))
'''
(OUT / "find.py").write_text(FIND, encoding="utf-8")
pos = json.loads(subprocess.check_output([FITZ_PY, str(OUT / "find.py"), str(OUT / "body.pdf"), str(OUT / "probe.json")], stderr=subprocess.DEVNULL))
miss = [x[1] for k in ("heads", "tabs", "figs") for x, p in zip(probe[k], pos[k]) if p <= 0]
print("Không tìm thấy trang:", miss)
H = [h[1] for h in heads]
p_ref, p_pl = pos["heads"][H.index("TÀI LIỆU THAM KHẢO")], pos["heads"][H.index("PHỤ LỤC")]
print(f"Nội dung chính (Mở đầu → hết Kết luận): {p_ref - 1} trang; TLTK {p_pl - p_ref} trang; phụ lục {pos['n'] - p_pl + 1} trang; tổng phần thân {pos['n']}")

# ---------- bìa + phần đầu ----------
logo = base64.b64encode((ROOT / "assets/logo_mau.png").read_bytes()).decode()
# Bìa theo mẫu BTL của Khoa (bài Java nhóm 24 chủ gửi 08/12): chữ đỏ, khung kép, bảng sinh viên, "Bắc Ninh – năm".
cover = f"""
<div class="frame"><div class="inner">
 <div class="c1">TRƯỜNG ĐẠI HỌC CÔNG NGHỆ ĐÔNG Á</div>
 <div class="c2 red b">KHOA CÔNG NGHỆ THÔNG TIN</div><div class="ul"></div>
 <img class="logo" src="data:image/png;base64,{logo}">
 <div class="kind red b">BÀI TẬP LỚN</div>
 <div class="l16 b" style="margin-top:30pt">HỌC PHẦN: <span class="red">XỬ LÝ ẢNH VÀ THỊ GIÁC MÁY TÍNH</span></div>
 <div class="l16 b red">Mã đề: 28</div>
 <div class="l16 b red">Đề tài: Phân cụm ảnh bằng thuật toán ISODATA</div>
 <div class="l16 b">LỚP TÍN CHỈ: Xử lý ảnh và thị giác máy tính-1-1-26(N06)</div>
 <div class="blk">
  <div class="b" style="margin-top:34pt"><span style="font-size:14pt">Giảng viên hướng dẫn: </span><span class="red" style="font-size:16pt">ThS. Đặng Khánh Trung</span></div>
  <div class="b" style="font-size:14pt;margin-top:20pt">Danh sách sinh viên thực hiện: Nhóm 32</div>
  <table class="sv"><colgroup><col style="width:28pt"><col style="width:104pt"><col style="width:161pt"><col style="width:116pt"></colgroup>
   <tr><th>TT</th><th>Mã sinh viên</th><th>Sinh viên thực hiện</th><th>Lớp hành chính</th></tr>
   <tr><td class="c">1</td><td>20231337</td><td>Trịnh Hoàng Thành</td><td>DCCNTT14.4</td></tr>
   <tr><td class="c">2</td><td>20231645</td><td>Bùi Huy Hùng</td><td>DCCNTT14.5</td></tr>
  </table>
 </div>
 <div class="b" style="font-size:13pt;margin-top:36pt">Bắc Ninh – <span class="red">2026</span></div>
</div></div>"""
COVER_CSS = """
@page { size: A4; margin: 0; }
body { margin: 0; }
.frame { position: absolute; top: 24pt; left: 24pt; right: 24pt; bottom: 24pt; border: 0.75pt solid #000; padding: 2pt; }
.inner { height: 100%; box-sizing: border-box; border: 2.25pt solid #000; padding-top: 52pt; text-align: center; text-indent: 0; line-height: 1.15; }
.inner div { text-indent: 0; }
.red { color: #ff0000; } .b { font-weight: bold; }
.c1 { font-size: 13pt; } .c2 { font-size: 13pt; margin-top: 12pt; }
.ul { width: 132pt; margin: 3pt auto 0; border-top: 0.75pt solid #000; }
.logo { width: 104pt; height: 104pt; margin-top: 18pt; }
.kind { font-size: 24pt; margin-top: 26pt; }
.l16 { font-size: 16pt; margin-top: 24pt; padding: 0 20pt; }
.blk { width: 409pt; margin: 0 auto; text-align: left; } .blk > div { padding-left: 5pt; }
table.sv { width: 409pt; table-layout: fixed; border-collapse: collapse; margin: 18pt 0 0; font-size: 13pt; }
table.sv th, table.sv td { border: 0.75pt solid #000; height: 31pt; padding: 0 6pt; vertical-align: middle; text-indent: 0; }
table.sv th { text-align: center; font-weight: bold; background: none; } table.sv td.c { text-align: center; padding: 0; }
"""
render(html_doc(cover, COVER_CSS), OUT / "cover.pdf", False)


def toc_rows(items, pages, cls=lambda x: ""):
    return "".join(f'<div class="toc {cls(it)}"><span class="t">{re.sub(r" (\S+) (\S+)$", lambda m: chr(160) + m.group(1) + chr(160) + m.group(2), plain(it[1] if isinstance(it, tuple) else it))}</span><span class="d"></span><span class="p">{p}</span></div>'
                   for it, p in zip(items, pages))


n_toc = H.index("PHỤ LỤC") + 1  # phụ lục chỉ hiện một dòng trong mục lục
toc = toc_rows(heads[:n_toc], pos["heads"][:n_toc], lambda h: f"l{h[0]}")
lst_fig = toc_rows([f"Hình {n}. {c}" for n, c in figs], pos["figs"])
lst_tab = toc_rows([f"Bảng {n}. {c}" for n, c in tabs], pos["tabs"])
KH = [("K", "Số cụm mong muốn, dùng để định hướng tách và gộp"), ("k_init", "Số tâm khởi tạo của ISODATA"),
      ("K*", "Số cụm ISODATA tìm được khi dừng"), ("k", "Số cụm cho trước của K-Means"),
      ("θN, θS, θC", "Ngưỡng số điểm tối thiểu, ngưỡng độ lệch chuẩn để tách, ngưỡng khoảng cách để gộp"),
      ("L", "Số cặp cụm gộp tối đa trong một vòng"), ("N", "Số điểm ảnh"), ("z<sub>j</sub>, N<sub>j</sub>", "Tâm và số điểm của cụm j"),
      ("D<sub>j</sub>, D", "Khoảng cách trung bình tới tâm trong cụm j, và trung bình của toàn ảnh"),
      ("σ<sub>max</sub>", "Độ lệch chuẩn lớn nhất theo các kênh màu của một cụm"), ("Y", "Mức xám, Y = 0,299R + 0,587G + 0,114B"),
      ("CIELAB", "Không gian màu CIE L*a*b*"), ("CPU", "Central Processing Unit (bộ xử lý trung tâm)"),
      ("DB", "Chỉ số Davies–Bouldin"), ("ISO, KM", "ISODATA, K-Means (trong các bảng kết quả)"),
      ("ISODATA", "Iterative Self-Organizing Data Analysis Technique"), ("MSE", "Mean Squared Error (sai số bình phương trung bình)"),
      ("PSNR", "Peak Signal-to-Noise Ratio (tỉ số tín hiệu đỉnh trên nhiễu)"), ("RGB, BGR", "Thứ tự kênh màu đỏ, lục, lam và lam, lục, đỏ"),
      ("Sil", "Hệ số Silhouette"), ("SSE", "Sum of Squared Errors (tổng bình phương sai số)"), ("TN1 đến TN4", "Thực nghiệm 1 đến thực nghiệm 4")]
kh = "<table><thead><tr><th style='width:3.5cm'>Ký hiệu, từ viết tắt</th><th>Ý nghĩa</th></tr></thead><tbody>" + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in KH) + "</tbody></table>"
loi_cam_on = """<h1>LỜI CẢM ƠN</h1>
<p>Nhóm em xin chân thành cảm ơn thầy ThS. Đặng Khánh Trung, giảng viên học phần Xử lý ảnh và thị giác máy tính, đã hướng dẫn nhóm trong các buổi học và buổi báo cáo tiến độ giữa kỳ. Những kiến thức về phân vùng ảnh và phân cụm trong học phần là nền tảng để nhóm thực hiện đề tài này.</p>
<p>Nhóm em cũng xin cảm ơn các thầy cô Khoa Công nghệ thông tin, Trường Đại học Công nghệ Đông Á đã truyền đạt kiến thức trong suốt quá trình học tập.</p>
<p>Do thời gian và kinh nghiệm còn hạn chế, báo cáo không tránh khỏi thiếu sót. Nhóm em rất mong nhận được ý kiến đóng góp của thầy để đề tài được hoàn thiện hơn.</p>
<p style="text-align:right;text-indent:0;margin-top:18pt"><i>Bắc Ninh, tháng 12 năm 2026</i><br>Nhóm sinh viên thực hiện<br><b>Trịnh Hoàng Thành<br>Bùi Huy Hùng</b></p>"""
FRONT_CSS = """
h1 { break-before: page; } h1:first-of-type { break-before: auto; }
.toc { position: relative; text-indent: 0; text-align: left; font-size: 13pt; line-height: 1.38; padding-right: 1.1cm; break-inside: avoid; }
.toc .t { position: relative; z-index: 1; background: #fff; padding-right: 3pt; }
.toc .d { position: absolute; left: 0; right: 1.1cm; bottom: 0; height: 1.38em; overflow: hidden; white-space: nowrap; }
.toc .d::before { content: "................................................................................................................................................................................................................................................................................................................................................................................................................"; }
.toc .p { position: absolute; right: 0; bottom: 0; }
.toc.l1 { font-weight: bold; margin-top: 4pt; } .toc.l2 { margin-left: 0.6cm; } .toc.l3 { margin-left: 1.4cm; font-style: italic; font-size: 12pt; }
"""
front = (loi_cam_on + "<h1>MỤC LỤC</h1>" + toc + "<h1>DANH MỤC HÌNH</h1>" + lst_fig + "<h1>DANH MỤC BẢNG</h1>" + lst_tab
         + "<h1>DANH MỤC KÝ HIỆU VÀ TỪ VIẾT TẮT</h1>" + kh)
render(html_doc(front, FRONT_CSS), OUT / "front.pdf", False)

MERGE = r'''
import sys, pymupdf
o = pymupdf.open()
for f in sys.argv[2:]: o.insert_pdf(pymupdf.open(f))
o.set_metadata({"title": "28_Nhom32_BaiThi - Phân cụm ảnh bằng thuật toán ISODATA", "author": "Nhóm 32: Trịnh Hoàng Thành, Bùi Huy Hùng"})
o.save(sys.argv[1], garbage=3, deflate=True); print("trang:", o.page_count)
'''
(OUT / "merge.py").write_text(MERGE, encoding="utf-8")
print(subprocess.check_output([FITZ_PY, str(OUT / "merge.py"), str(FINAL), str(OUT / "cover.pdf"), str(OUT / "front.pdf"), str(OUT / "body.pdf")],
                              stderr=subprocess.DEVNULL).decode().strip())
print("Xong:", FINAL)
