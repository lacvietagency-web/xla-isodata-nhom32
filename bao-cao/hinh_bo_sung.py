"""Hình và số liệu bổ sung cho báo cáo (chạy từ thư mục dự án): tập dữ liệu, độ chính xác từng seed."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from isodata import isodata, kmeans  # noqa: E402
from thuc_nghiem import TEN, THAM_SO, do_chinh_xac, tap_anh  # noqa: E402

OUT = Path(__file__).parent / "assets" / "fig"
ds, nhan_chuan = tap_anh()

fig, ax = plt.subplots(2, 4, figsize=(12, 5.6))
ax = ax.ravel()
for a, (ten, im) in zip(ax, ds.items()):
    a.imshow(im)
    a.set_title(f"{TEN[ten].replace(' (thầy)', '')}\n{im.shape[1]}×{im.shape[0]} px", fontsize=10)
    a.axis("off")
ax[-1].imshow(plt.get_cmap("tab10")(nhan_chuan))
ax[-1].set_title("Nhãn chuẩn của ảnh tổng hợp\n(5 vùng)", fontsize=10)
ax[-1].axis("off")
fig.tight_layout()
fig.savefig(OUT / "tap_du_lieu.png", dpi=130)
plt.close(fig)

X = ds["tong_hop"].reshape(-1, 3).astype(np.float64)
kq = {"iso": [], "km5": []}
for s in range(5):
    r = isodata(X, seed=s, **THAM_SO)
    kq["iso"].append([len(r["tam"]), round(do_chinh_xac(nhan_chuan, r["nhan"].reshape(nhan_chuan.shape)) * 100, 1)])
    r = kmeans(X, 5, seed=s)
    kq["km5"].append([r["so_vong"], round(do_chinh_xac(nhan_chuan, r["nhan"].reshape(nhan_chuan.shape)) * 100, 1)])
X = ds["astronaut"].reshape(-1, 3).astype(np.float64)
kq["astronaut_K"] = [len(isodata(X, seed=s, **THAM_SO)["tam"]) for s in range(5)]
kq["N"] = {k: int(v.shape[0] * v.shape[1]) for k, v in ds.items()}
(OUT / "so_lieu_them.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1))
print(kq)
