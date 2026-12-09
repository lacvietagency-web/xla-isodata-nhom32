"""Thực nghiệm Đề 28: ISODATA vs K-Means trên cùng tập ảnh.

Chạy:  .venv/bin/python thuc_nghiem.py      -> ghi hình + bảng vào results/
"""
import csv
import glob
import json
import os

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.optimize import linear_sum_assignment  # noqa: E402
from skimage import data  # noqa: E402

from isodata import davies_bouldin, isodata, kmeans, mse_psnr, silhouette  # noqa: E402

OUT = "results"
CANH_MAX = 320                        # thu nhỏ ảnh để chạy nhanh (cạnh dài 320 px)
THAM_SO = dict(K=6, k_init=4, theta_n=0.01, theta_s=25.0, theta_c=30.0, L=2)
SEEDS = range(5)
plt.rcParams.update({"font.size": 9, "figure.dpi": 130})


# ------------------------------------------------------------------ dữ liệu
def thu_nho(im):
    h, w = im.shape[:2]
    f = CANH_MAX / max(h, w)
    return cv2.resize(im, (round(w * f), round(h * f)), interpolation=cv2.INTER_AREA) if f < 1 else im


def anh_tong_hop(seed=0, nhieu=15):
    """Ảnh tổng hợp 240x320 có 5 vùng màu biết trước (nhãn chuẩn) + nhiễu Gauss."""
    nhan = np.zeros((240, 320), np.uint8)
    cv2.rectangle(nhan, (20, 20), (130, 110), 1, -1)
    cv2.circle(nhan, (230, 70), 50, 2, -1)
    cv2.fillPoly(nhan, [np.array([[40, 220], [140, 220], [90, 130]])], 3)
    cv2.ellipse(nhan, (235, 175), (65, 40), 20, 0, 360, 4, -1)
    mau = np.array([[70, 90, 110], [220, 70, 60], [240, 200, 60], [60, 170, 80], [150, 80, 190]], float)
    rng = np.random.default_rng(seed)
    im = mau[nhan] + rng.normal(0, nhieu, (240, 320, 3))
    return np.clip(im, 0, 255).astype(np.uint8), nhan


def tap_anh():
    ds = {}
    for f in sorted(glob.glob("data/*.*")):  # chỉ tệp ảnh, bỏ qua thư mục con (data/bsds500)
        ds[os.path.splitext(os.path.basename(f))[0]] = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB)
    ds["coffee"], ds["chelsea"], ds["astronaut"] = data.coffee(), data.chelsea(), data.astronaut()
    ds = {k: thu_nho(v) for k, v in ds.items()}
    ds["tong_hop"], nhan = anh_tong_hop()
    return ds, nhan


TEN = {"anhcam": "Ảnh cam (thầy)", "anhconduong": "Ảnh con đường (thầy)", "anhgiochuoi": "Ảnh giỏ chuối (thầy)",
       "coffee": "Coffee", "chelsea": "Chelsea (mèo)", "astronaut": "Astronaut", "tong_hop": "Ảnh tổng hợp 5 vùng"}


def do_chinh_xac(nhan_chuan, nhan_du_doan):
    """Ghép cụm với vùng chuẩn bằng thuật toán Hungary rồi tính tỉ lệ điểm đúng."""
    a, b = nhan_chuan.ravel(), nhan_du_doan.ravel()
    M = np.zeros((a.max() + 1, b.max() + 1))
    np.add.at(M, (a, b), 1)
    r, c = linear_sum_assignment(-M)
    return float(M[r, c].sum() / len(a))


def anh_cum(X, r, shape):
    return np.clip(r["tam"][r["nhan"]], 0, 255).astype(np.uint8).reshape(shape)


def danh_gia(X, r):
    mse, psnr = mse_psnr(X, r["nhan"], r["tam"])
    return dict(K=len(r["tam"]), psnr=psnr, db=davies_bouldin(X, r["nhan"], r["tam"]),
                sil=silhouette(X, r["nhan"]), tg=r["thoi_gian"])


# ------------------------------------------------------------------ hình
def ve_phan_cum(ten, im, r_iso, r_km, X):
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.2))
    for a, (anh, tieu_de) in zip(ax, [(im, "Ảnh gốc"),
                                      (anh_cum(X, r_km, im.shape), f"K-Means (k = {len(r_km['tam'])})"),
                                      (anh_cum(X, r_iso, im.shape), f"ISODATA (tự tìm K* = {len(r_iso['tam'])})")]):
        a.imshow(anh)
        a.set_title(tieu_de)
        a.axis("off")
    fig.suptitle(TEN[ten], fontweight="bold")
    fig.tight_layout()
    fig.savefig(f"{OUT}/phan_cum_{ten}.png")
    plt.close(fig)
    cv2.imwrite(f"{OUT}/isodata_{ten}.png", cv2.cvtColor(anh_cum(X, r_iso, im.shape), cv2.COLOR_RGB2BGR))


def ve_histogram(ten, X, r_iso, r_km):
    """Histogram mức xám (độ sáng) chồng theo cụm: thấy mỗi cụm chiếm dải sáng nào."""
    xam = X @ np.array([0.299, 0.587, 0.114])
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.2), sharey=True)
    for a, r, tieu_de in [(ax[0], r_iso, "ISODATA"), (ax[1], r_km, "K-Means")]:
        thu_tu = np.argsort(r["tam"] @ np.array([0.299, 0.587, 0.114]))
        a.hist([xam[r["nhan"] == j] for j in thu_tu], bins=64, range=(0, 255), stacked=True,
               color=[np.clip(r["tam"][j], 0, 255) / 255 for j in thu_tu], edgecolor="none")
        a.set_title(f"{tieu_de}: histogram mức xám theo {len(r['tam'])} cụm")
        a.set_xlabel("mức xám")
    ax[0].set_ylabel("số điểm ảnh")
    fig.suptitle(TEN[ten], fontweight="bold")
    fig.tight_layout()
    fig.savefig(f"{OUT}/histogram_{ten}.png")
    plt.close(fig)


def ve_hoi_tu(ten, r_iso):
    ls = r_iso["lich_su"]
    v = [h["vong"] for h in ls]
    fig, a1 = plt.subplots(figsize=(6, 3))
    a1.plot(v, [h["K"] for h in ls], "o-", color="#2454B8", label="số cụm")
    a1.set_xlabel("vòng ISODATA")
    a1.set_ylabel("số cụm", color="#2454B8")
    a2 = a1.twinx()
    a2.plot(v, [h["sse"] / 1e6 for h in ls], "s--", color="#C0392B", label="SSE")
    a2.set_ylabel("SSE (triệu)", color="#C0392B")
    for h in ls:
        if h["su_kien"]:
            nhan = ", ".join(f"{'tách' if k == 'tach' else 'gộp' if k == 'gop' else 'loại'} {n}" for k, n in h["su_kien"])
            a1.annotate(nhan, (h["vong"], h["K"]), textcoords="offset points", xytext=(4, 6), fontsize=7)
    a1.set_title(f"Quá trình hội tụ ISODATA - {TEN[ten]}")
    fig.tight_layout()
    fig.savefig(f"{OUT}/hoi_tu_{ten}.png")
    plt.close(fig)


# ------------------------------------------------------------------ chạy
def main():
    os.makedirs(OUT, exist_ok=True)
    ds, nhan_chuan = tap_anh()
    kq = {"tham_so": THAM_SO, "anh": {}}

    # TN1: so sánh trên cùng tập ảnh, mỗi ảnh 5 seed; K-Means dùng đúng K* của ISODATA
    hang = []
    for ten, im in ds.items():
        X = im.reshape(-1, 3).astype(np.float64)
        iso, km = [], []
        for s in SEEDS:
            r_iso = isodata(X, seed=s, **THAM_SO)
            r_km = kmeans(X, len(r_iso["tam"]), seed=s)
            iso.append(danh_gia(X, r_iso))
            km.append(danh_gia(X, r_km))
            if ten == "tong_hop":
                iso[-1]["acc"] = do_chinh_xac(nhan_chuan, r_iso["nhan"].reshape(nhan_chuan.shape))
                km[-1]["acc"] = do_chinh_xac(nhan_chuan, r_km["nhan"].reshape(nhan_chuan.shape))
            if s == 0:
                ve_phan_cum(ten, im, r_iso, r_km, X)
                ve_histogram(ten, X, r_iso, r_km)
                ve_hoi_tu(ten, r_iso)
                kq["anh"][ten] = {"kich_thuoc": list(im.shape[:2]), "lich_su_isodata": r_iso["lich_su"],
                                  "cum_isodata": [{"mau": [round(c) for c in r_iso["tam"][j]],
                                                   "ti_le": round(float((r_iso["nhan"] == j).mean()) * 100, 1)}
                                                  for j in range(len(r_iso["tam"]))]}
        tb = lambda L, k: float(np.mean([d[k] for d in L]))  # noqa: E731
        do_lech = lambda L, k: float(np.std([d[k] for d in L]))  # noqa: E731
        dong = {"anh": ten, "K_tb": tb(iso, "K"), "K_min": min(d["K"] for d in iso), "K_max": max(d["K"] for d in iso)}
        for ten_tt, L in (("iso", iso), ("km", km)):
            for k in ("psnr", "db", "sil", "tg"):
                dong[f"{ten_tt}_{k}"] = tb(L, k)
            dong[f"{ten_tt}_psnr_std"] = do_lech(L, "psnr")
            if "acc" in L[0]:
                dong[f"{ten_tt}_acc"] = tb(L, "acc")
        hang.append(dong)
        print(f"TN1 {ten:12s} K*={dong['K_tb']:.1f} [{dong['K_min']}-{dong['K_max']}] "
              f"PSNR iso {dong['iso_psnr']:.2f}±{dong['iso_psnr_std']:.2f} / km {dong['km_psnr']:.2f}±{dong['km_psnr_std']:.2f} "
              f"DB {dong['iso_db']:.3f}/{dong['km_db']:.3f} t {dong['iso_tg']:.2f}/{dong['km_tg']:.2f}s", flush=True)
    kq["tn1"] = hang
    with open(f"{OUT}/tn1_so_sanh.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(hang[-1].keys()))
        w.writeheader()
        w.writerows(hang)

    # TN2: ảnh hưởng của số tâm khởi tạo -> ISODATA hội tụ về K* gần nhau, K-Means giữ nguyên k
    k_inits = [2, 4, 8, 12, 16]
    tn2 = {}
    for ten in ["anhcam", "anhconduong", "anhgiochuoi", "coffee", "tong_hop"]:
        X = ds[ten].reshape(-1, 3).astype(np.float64)
        tn2[ten] = []
        for k0 in k_inits:
            r = isodata(X, seed=0, **{**THAM_SO, "k_init": k0})
            tn2[ten].append({"k_init": k0, "K": len(r["tam"]), "psnr": mse_psnr(X, r["nhan"], r["tam"])[1]})
        print("TN2", ten, [(d["k_init"], d["K"]) for d in tn2[ten]], flush=True)
    kq["tn2"] = tn2
    fig, ax = plt.subplots(figsize=(5.5, 3.4))
    for ten, L in tn2.items():
        ax.plot(k_inits, [d["K"] for d in L], "o-", label=TEN[ten])
    ax.plot(k_inits, k_inits, "k:", label="K-Means (K = k khởi tạo)")
    ax.set_xlabel("số tâm khởi tạo")
    ax.set_ylabel("số cụm cuối cùng")
    ax.set_title("TN2 - Số cụm cuối theo số tâm khởi tạo")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(f"{OUT}/tn2_k_khoi_tao.png")
    plt.close(fig)

    # TN3: ảnh hưởng của ngưỡng tách theta_s (theta_c = theta_s + 5)
    thetas = [15, 20, 25, 30, 35, 40]
    tn3 = {}
    for ten in ["anhcam", "anhconduong", "anhgiochuoi", "coffee", "tong_hop"]:
        X = ds[ten].reshape(-1, 3).astype(np.float64)
        tn3[ten] = []
        for ts in thetas:
            r = isodata(X, seed=0, **{**THAM_SO, "theta_s": ts, "theta_c": ts + 5})
            tn3[ten].append({"theta_s": ts, "K": len(r["tam"]), "psnr": mse_psnr(X, r["nhan"], r["tam"])[1]})
        print("TN3", ten, [(d["theta_s"], d["K"]) for d in tn3[ten]], flush=True)
    kq["tn3"] = tn3
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    for ten, L in tn3.items():
        ax[0].plot(thetas, [d["K"] for d in L], "o-", label=TEN[ten])
        ax[1].plot(thetas, [d["psnr"] for d in L], "o-", label=TEN[ten])
    ax[0].set(xlabel="θS (θC = θS + 5)", ylabel="số cụm K*", title="Số cụm theo ngưỡng tách")
    ax[1].set(xlabel="θS (θC = θS + 5)", ylabel="PSNR (dB)", title="Chất lượng ảnh phân cụm")
    ax[0].legend(fontsize=7)
    fig.suptitle("TN3 - Ảnh hưởng của ngưỡng tách/gộp", fontweight="bold")
    fig.tight_layout()
    fig.savefig(f"{OUT}/tn3_nguong.png")
    plt.close(fig)

    # TN4: ảnh tổng hợp có nhãn chuẩn (5 vùng): ISODATA tự tìm K, K-Means phải đoán k
    im = ds["tong_hop"]
    X = im.reshape(-1, 3).astype(np.float64)
    cac_kq = [("Ảnh vào (5 vùng + nhiễu)", im), ("Nhãn chuẩn", nhan_chuan)]
    for k0 in (2, 12):
        r = isodata(X, seed=0, **{**THAM_SO, "k_init": k0})
        cac_kq.append((f"ISODATA k_init={k0}, tìm được K*={len(r['tam'])}", r))
    for k in (3, 5, 8):
        cac_kq.append((f"K-Means k={k}", kmeans(X, k, seed=0)))
    tn4 = []
    bang_mau = plt.get_cmap("tab10")
    fig, ax = plt.subplots(2, 4, figsize=(12, 5.4))
    ax = ax.ravel()
    ax[-1].axis("off")
    for a, (tieu_de, r) in zip(ax, cac_kq):
        if isinstance(r, np.ndarray):
            a.imshow(r if r.ndim == 3 else bang_mau(r))
        else:  # mỗi cụm 1 màu riêng để thấy rõ cụm bị tách/gộp sai
            nhan = r["nhan"].reshape(nhan_chuan.shape)
            acc = do_chinh_xac(nhan_chuan, nhan)
            tn4.append({"phuong_phap": tieu_de, "K": len(r["tam"]), "acc": acc})
            a.imshow(bang_mau(nhan % 10))
            tieu_de += f"\nđúng {acc * 100:.1f}%"
        a.set_title(tieu_de, fontsize=10)
        a.axis("off")
    fig.tight_layout()
    fig.savefig(f"{OUT}/tn4_anh_tong_hop.png")
    plt.close(fig)
    kq["tn4"] = tn4
    print("TN4", tn4, flush=True)

    with open(f"{OUT}/ket_qua.json", "w", encoding="utf-8") as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    print("Xong -> results/")


if __name__ == "__main__":
    main()
