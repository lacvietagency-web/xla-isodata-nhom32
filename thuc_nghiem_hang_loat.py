"""Thực nghiệm 5: chạy ISODATA và K-Means hàng loạt trên 60 ảnh cùng lúc.

- 30 ảnh thật: 24 ảnh tập test BSDS500 (tự tải về data/bsds500/ lần đầu) + 6 ảnh thật của TN1.
- 30 ảnh tổng hợp có nhãn chuẩn, số vùng K đúng từ 3 đến 7 (mỗi giá trị 6 ảnh).
Mỗi ảnh chạy 5 seed. Kết quả ghi vào results/hang_loat/.

Chạy:  .venv/bin/python thuc_nghiem_hang_loat.py
"""
import csv
import json
import os
import time
import urllib.request

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from isodata import isodata, kmeans  # noqa: E402
from thuc_nghiem import SEEDS, TEN, THAM_SO, anh_cum, danh_gia, do_chinh_xac, tap_anh, thu_nho  # noqa: E402

OUT = "results/hang_loat"
BSDS = "data/bsds500"
BSDS_ANH = ["100007", "100039", "100099", "10081", "101027", "101084", "102062", "103006", "103029", "103078", "104010",
            "104055", "105027", "106005", "106047", "107014", "107045", "107072", "108004", "108036", "108069", "109055",
            "112056", "112090"]
K_DOAN = 5          # số cụm "đoán" cho K-Means khi không biết ảnh có bao nhiêu vùng
plt.rcParams.update({"font.size": 9, "figure.dpi": 130})


def anh_bsds():
    """24 ảnh đầu (theo tên) của tập test BSDS500, tải từ GitHub BIDS/BSDS500 lần đầu chạy."""
    os.makedirs(BSDS, exist_ok=True)
    ds = {}
    for ma in BSDS_ANH:
        f = f"{BSDS}/{ma}.jpg"
        if not os.path.exists(f):
            urllib.request.urlretrieve(f"https://raw.githubusercontent.com/BIDS/BSDS500/master/BSDS500/data/images/test/{ma}.jpg", f)
        ds[f"BSDS {ma}"] = thu_nho(cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB))
    return ds


def anh_tong_hop_k(i, k, nhieu=15):
    """Ảnh 240x320 chia k vùng (Voronoi), mỗi vùng >= 4% ảnh, các màu cách nhau >= 80, nhiễu Gauss."""
    rng = np.random.default_rng(1000 + i)
    yy, xx = np.mgrid[0:240, 0:320]
    while True:
        p = rng.uniform([0, 0], [320, 240], (k, 2))
        nhan = ((xx[..., None] - p[:, 0]) ** 2 + (yy[..., None] - p[:, 1]) ** 2).argmin(-1)
        if np.bincount(nhan.ravel(), minlength=k).min() >= 0.04 * nhan.size:
            break
    while True:
        mau = rng.integers(20, 236, (k, 3)).astype(float)
        d = np.sqrt(((mau[:, None] - mau[None]) ** 2).sum(-1)) + np.eye(k) * 1e9
        if d.min() >= 80:
            break
    im = mau[nhan] + rng.normal(0, nhieu, (240, 320, 3))
    return np.clip(im, 0, 255).astype(np.uint8), nhan.astype(np.uint8)


def ve_luoi(muc, cot, ten_file, so_cap=2):
    """Lưới ảnh: mỗi mục là danh sách (ảnh, tiêu đề) theo cột; so_cap mục trên một hàng."""
    hang = -(-len(muc) // so_cap)
    fig, ax = plt.subplots(hang, cot * so_cap, figsize=(1.55 * cot * so_cap, 1.32 * hang), squeeze=False)
    for a in ax.ravel():
        a.axis("off")
    for n, m in enumerate(muc):
        for c, (anh, td) in enumerate(m):
            a = ax[n // so_cap, (n % so_cap) * cot + c]
            a.imshow(anh)
            a.set_title(td, fontsize=8.5, pad=2)
    fig.tight_layout(pad=0.3, h_pad=0.4, w_pad=0.2)
    fig.savefig(f"{OUT}/{ten_file}", dpi=160)
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    t_bat_dau = time.perf_counter()
    ds, _ = tap_anh()
    that = {k: v for k, v in ds.items() if k != "tong_hop"}
    that.update(anh_bsds())

    # ---------------- 30 ảnh thật: ISODATA tự tìm K*, K-Means chạy với đúng K* (5 seed)
    hang_that, luoi_that = [], []
    for ten, im in that.items():
        X = im.reshape(-1, 3).astype(np.float64)
        iso, km = [], []
        for s in SEEDS:
            r_iso = isodata(X, seed=s, **THAM_SO)
            r_km = kmeans(X, len(r_iso["tam"]), seed=s)
            iso.append(danh_gia(X, r_iso))
            km.append(danh_gia(X, r_km))
            if s == 0:
                k0 = len(r_iso["tam"])
                luoi_that.append([(im, TEN.get(ten, ten).replace(" (thầy)", "")),
                                  (anh_cum(X, r_km, im.shape), f"K-Means k = {k0}"),
                                  (anh_cum(X, r_iso, im.shape), f"ISODATA K* = {k0}")])
        tb = lambda L, k: float(np.mean([d[k] for d in L]))  # noqa: E731
        dong = {"anh": ten, "N": X.shape[0], "K_seed0": iso[0]["K"],
                "K_min": min(d["K"] for d in iso), "K_max": max(d["K"] for d in iso)}
        for tt, L in (("iso", iso), ("km", km)):
            for k in ("psnr", "db", "sil", "tg"):
                dong[f"{tt}_{k}"] = tb(L, k)
            dong[f"{tt}_psnr_std"] = float(np.std([d["psnr"] for d in L]))
        hang_that.append(dong)
        print(f"that {ten:12s} K*={dong['K_seed0']} [{dong['K_min']}-{dong['K_max']}] "
              f"PSNR {dong['iso_psnr']:.2f}/{dong['km_psnr']:.2f} t {dong['iso_tg']:.2f}/{dong['km_tg']:.2f}", flush=True)

    # ---------------- 30 ảnh tổng hợp có nhãn: ISODATA, K-Means k đúng, K-Means k đoán = 5
    hang_th, luoi_th = [], []
    for i in range(30):
        k_dung = 3 + i % 5
        im, nhan = anh_tong_hop_k(i, k_dung)
        X = im.reshape(-1, 3).astype(np.float64)
        for s in SEEDS:
            r_iso = isodata(X, seed=s, **THAM_SO)
            r_kd = kmeans(X, k_dung, seed=s)
            r_k5 = kmeans(X, K_DOAN, seed=s)
            acc = {t: do_chinh_xac(nhan, r["nhan"].reshape(nhan.shape)) for t, r in
                   (("iso", r_iso), ("km_dung", r_kd), ("km_doan", r_k5))}
            hang_th.append({"anh": f"th{i + 1:02d}", "K_dung": k_dung, "seed": s, "K_iso": len(r_iso["tam"]),
                            "acc_iso": acc["iso"], "acc_km_dung": acc["km_dung"], "acc_km_doan": acc["km_doan"]})
            if s == 0:
                cm = plt.get_cmap("tab10")
                luoi_th.append([(im, f"Ảnh {i + 1}: {k_dung} vùng"),
                                (cm(r_iso["nhan"].reshape(nhan.shape) % 10),
                                 f"ISODATA K* = {len(r_iso['tam'])}, {acc['iso'] * 100:.1f}%"),
                                (cm(r_k5["nhan"].reshape(nhan.shape) % 10),
                                 f"K-Means k = {K_DOAN}, {acc['km_doan'] * 100:.1f}%")])
        print(f"tong_hop {i + 1:02d} K={k_dung}", [(d["K_iso"], round(d["acc_iso"], 3), round(d["acc_km_dung"], 3))
                                                   for d in hang_th[-5:]], flush=True)

    tong_tg = time.perf_counter() - t_bat_dau
    for ten_f, H in (("tn5_anh_that.csv", hang_that), ("tn5_tong_hop.csv", hang_th)):
        with open(f"{OUT}/{ten_f}", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(H[0].keys()))
            w.writeheader()
            w.writerows(H)

    # ---------------- hình
    for j in range(3):
        ve_luoi(luoi_that[j * 10:(j + 1) * 10], 3, f"tn5_luoi_that_{j + 1}.png")
        ve_luoi(luoi_th[j * 10:(j + 1) * 10], 3, f"tn5_luoi_tong_hop_{j + 1}.png")

    fig, ax = plt.subplots(1, 3, figsize=(11, 3.2))
    K0 = [d["K_seed0"] for d in hang_that]
    ks = range(min(K0), max(K0) + 1)
    ax[0].bar(ks, [K0.count(k) for k in ks], color="#2454B8")
    ax[0].set(xlabel="K* ISODATA tự tìm (seed 0)", ylabel="số ảnh", title="30 ảnh thật: phân bố K*")
    ax[1].scatter([d["km_psnr"] for d in hang_that], [d["iso_psnr"] for d in hang_that], s=14, color="#2454B8")
    lo = min(min(d["km_psnr"], d["iso_psnr"]) for d in hang_that) - 0.5
    hi = max(max(d["km_psnr"], d["iso_psnr"]) for d in hang_that) + 0.5
    ax[1].plot([lo, hi], [lo, hi], "k:")
    ax[1].set(xlabel="PSNR K-Means (dB)", ylabel="PSNR ISODATA (dB)", title="30 ảnh thật: PSNR cùng số cụm")
    kd = range(3, 8)
    for dx, (t, nhan, mau) in zip((-0.27, 0, 0.27), (("acc_iso", "ISODATA", "#2454B8"),
                                                     ("acc_km_dung", "K-Means k đúng", "#7F8C8D"),
                                                     ("acc_km_doan", f"K-Means k = {K_DOAN}", "#C0392B"))):
        ax[2].bar([k + dx for k in kd], [np.mean([d[t] for d in hang_th if d["K_dung"] == k]) * 100 for k in kd],
                  0.27, label=nhan, color=mau)
    ax[2].set(xlabel="số vùng đúng của ảnh", ylabel="độ chính xác TB (%)", ylim=(50, 101),
              title="30 ảnh tổng hợp: độ chính xác")
    ax[2].legend(fontsize=7, loc="lower left")
    fig.tight_layout()
    fig.savefig(f"{OUT}/tn5_tong_ket.png")
    plt.close(fig)

    with open(f"{OUT}/ket_qua_hang_loat.json", "w", encoding="utf-8") as f:
        json.dump({"tham_so": THAM_SO, "k_doan": K_DOAN, "tong_thoi_gian_s": tong_tg,
                   "anh_that": hang_that, "tong_hop": hang_th}, f, ensure_ascii=False, indent=1)
    print(f"Xong {len(hang_that)} ảnh thật + 30 ảnh tổng hợp trong {tong_tg:.0f} s -> {OUT}/")


if __name__ == "__main__":
    main()
