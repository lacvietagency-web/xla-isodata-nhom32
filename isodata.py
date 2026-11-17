"""Đề 28 - Phân cụm ảnh bằng thuật toán ISODATA (so sánh với K-Means).

Cả hai thuật toán tự cài đặt bằng NumPy (không dùng cv2.kmeans / sklearn).
Mỗi điểm ảnh là 1 vector màu (R, G, B); khoảng cách là Euclid trên giá trị màu,
đúng như bài giảng Chương 6 (6.2.1 K-Means, 6.2.2 ISODATA).

ISODATA theo Ball & Hall (1965), trình bày trong Tou & Gonzalez (1974):
  1. Khởi tạo k_init tâm cụm ngẫu nhiên từ dữ liệu.
  2. Gán mỗi điểm vào tâm gần nhất.
  3. Loại cụm có ít hơn theta_n điểm.
  4. Cập nhật tâm = trung bình các điểm trong cụm.
  5. Tính D_j (khoảng cách TB tới tâm của cụm j) và D (TB toàn bộ).
  6. Điều chỉnh số cụm:
     - còn ít cụm (<= K/2) hoặc vòng lẻ  -> thử TÁCH cụm có độ lệch chuẩn lớn;
     - còn nhiều cụm (>= 2K) hoặc vòng chẵn -> thử GỘP các cặp tâm gần nhau.
  7. Lặp lại tới khi cấu trúc cụm ổn định hoặc hết max_iter vòng.
"""
import time

import numpy as np


def khoang_cach2(X, C):
    """Bình phương khoảng cách Euclid giữa N điểm X (N,d) và K tâm C (K,d) -> (N,K)."""
    d = (X * X).sum(1)[:, None] - 2.0 * X @ C.T + (C * C).sum(1)[None, :]
    return np.maximum(d, 0.0)  # sai số làm tròn có thể cho số âm rất nhỏ


def gan_cum(X, C):
    """Bước gán cụm: mỗi điểm về tâm gần nhất. Trả về nhãn và bình phương khoảng cách."""
    d = khoang_cach2(X, C)
    nhan = d.argmin(1)
    return nhan, d[np.arange(len(X)), nhan]


def cap_nhat_tam(X, nhan, C):
    """Bước cập nhật tâm: trung bình các điểm của cụm; cụm rỗng giữ tâm cũ."""
    K = len(C)
    dem = np.bincount(nhan, minlength=K)
    tong = np.zeros_like(C)
    np.add.at(tong, nhan, X)
    C_moi = C.copy()
    co = dem > 0
    C_moi[co] = tong[co] / dem[co, None]
    return C_moi, dem


def kmeans(X, k, max_iter=100, tol=0.2, seed=0):
    """K-Means thủ công như slide 6.2.1 (khởi tạo ngẫu nhiên k điểm của dữ liệu)."""
    t0 = time.perf_counter()
    rng = np.random.default_rng(seed)
    C = X[rng.choice(len(X), k, replace=False)].astype(np.float64)
    lich_su = []
    for it in range(1, max_iter + 1):
        nhan, d2 = gan_cum(X, C)
        C_moi, _ = cap_nhat_tam(X, nhan, C)
        lich_su.append({"vong": it, "K": k, "sse": float(d2.sum()), "su_kien": []})
        dich = np.abs(C_moi - C).max()
        C = C_moi
        if dich < tol:
            break
    nhan, d2 = gan_cum(X, C)
    return {"nhan": nhan, "tam": C, "so_vong": it, "sse": float(d2.sum()),
            "lich_su": lich_su, "thoi_gian": time.perf_counter() - t0}


def isodata(X, K=6, k_init=4, theta_n=0.01, theta_s=18.0, theta_c=25.0,
            L=2, he_so_tach=0.5, max_iter=30, vong_trong=20, tol=0.2, seed=0):
    """ISODATA tự cài đặt.

    K        : số cụm mong muốn (chỉ là định hướng, kết quả có thể khác).
    k_init   : số tâm khởi tạo.
    theta_n  : số điểm tối thiểu của 1 cụm; nếu < 1 thì hiểu là tỉ lệ trên tổng số điểm.
    theta_s  : ngưỡng độ lệch chuẩn để TÁCH (đơn vị mức màu 0..255).
    theta_c  : ngưỡng khoảng cách tâm để GỘP.
    L        : số cặp tối đa được gộp trong một vòng.
    he_so_tach: tâm mới = tâm cũ +/- he_so_tach * sigma_max theo thành phần có sigma lớn nhất.
    max_iter : số vòng ISODATA tối đa (mỗi vòng có tối đa 1 lần quyết định tách/gộp).
    vong_trong, tol: số lần gán-cập nhật tối đa trong 1 vòng; dừng sớm khi tâm dịch < tol
               (tol = 0.2 giống tiêu chí cv2.kmeans trong slide).
    """
    t0 = time.perf_counter()
    rng = np.random.default_rng(seed)
    N = len(X)
    nmin = int(theta_n * N) if theta_n < 1 else int(theta_n)
    C = X[rng.choice(N, k_init, replace=False)].astype(np.float64)
    lich_su = []
    on_dinh = 0  # số vòng liên tiếp không tách/gộp/loại và tâm gần như đứng yên

    for it in range(1, max_iter + 1):
        su_kien = []
        # Bước 2-4: gán cụm, loại cụm nhỏ, cập nhật tâm; lặp tới khi tâm ổn định
        # (để 2 tâm vừa tách kịp tách xa nhau trước khi xét gộp).
        for _ in range(vong_trong):
            nhan, _ = gan_cum(X, C)
            dem = np.bincount(nhan, minlength=len(C))
            giu = dem >= nmin
            if not giu.all() and giu.sum() >= 1:
                su_kien.append(("loai", int((~giu).sum())))
                C = C[giu]
                nhan, _ = gan_cum(X, C)
            C_moi, dem = cap_nhat_tam(X, nhan, C)
            dich = np.abs(C_moi - C).max()
            C = C_moi
            if dich < tol:
                break
        nhan, _ = gan_cum(X, C)
        dem = np.bincount(nhan, minlength=len(C))
        # Bước 5: khoảng cách trung bình trong từng cụm và toàn bộ
        dist = np.sqrt(khoang_cach2(X, C)[np.arange(N), nhan])
        Dj = np.bincount(nhan, weights=dist, minlength=len(C)) / np.maximum(dem, 1)
        D = dist.mean()

        # Bước 6: quyết định tách hay gộp
        Nc = len(C)
        if it == max_iter:
            pass  # vòng cuối: không đổi cấu trúc
        elif Nc <= K // 2 or (it % 2 == 1 and Nc < 2 * K):
            C, so_tach = _tach(X, nhan, C, dem, Dj, D, K, nmin, theta_s, he_so_tach)
            if so_tach:
                su_kien.append(("tach", so_tach))
            elif Nc > 1:  # không tách được thì thử gộp
                C, so_gop = _gop(C, dem, theta_c, L)
                if so_gop:
                    su_kien.append(("gop", so_gop))
        else:
            C, so_gop = _gop(C, dem, theta_c, L)
            if so_gop:
                su_kien.append(("gop", so_gop))

        sse = float((dist ** 2).sum())
        lich_su.append({"vong": it, "K": Nc, "sse": sse, "su_kien": su_kien})
        on_dinh = on_dinh + 1 if not su_kien else 0
        if on_dinh >= 2:  # 2 vòng liền (1 vòng thử tách + 1 vòng thử gộp) không đổi
            break

    # Gán lần cuối để nhãn khớp với tâm cuối cùng
    nhan, d2 = gan_cum(X, C)
    C, _ = cap_nhat_tam(X, nhan, C)
    nhan, d2 = gan_cum(X, C)
    return {"nhan": nhan, "tam": C, "so_vong": it, "sse": float(d2.sum()),
            "lich_su": lich_su, "thoi_gian": time.perf_counter() - t0}


def _tach(X, nhan, C, dem, Dj, D, K, nmin, theta_s, he_so_tach):
    """Tách cụm có độ lệch chuẩn lớn nhất (theo 1 kênh màu) vượt theta_s."""
    Nc = len(C)
    tam_moi, so_tach = [], 0
    for j in range(Nc):
        diem = X[nhan == j]
        if len(diem) < 2:
            tam_moi.append(C[j])
            continue
        sigma = diem.std(0)
        m = sigma.argmax()
        du_lon = (Dj[j] > D and dem[j] > 2 * (nmin + 1)) or Nc <= K // 2
        if sigma[m] > theta_s and du_lon:
            gamma = np.zeros_like(C[j])
            gamma[m] = he_so_tach * sigma[m]
            tam_moi += [C[j] + gamma, C[j] - gamma]
            so_tach += 1
        else:
            tam_moi.append(C[j])
    return np.array(tam_moi), so_tach


def _gop(C, dem, theta_c, L):
    """Gộp tối đa L cặp tâm có khoảng cách < theta_c (cặp gần nhất trước)."""
    Nc = len(C)
    if Nc < 2:
        return C, 0
    d = np.sqrt(khoang_cach2(C, C))
    i, j = np.triu_indices(Nc, 1)
    cap = sorted((d[a, b], a, b) for a, b in zip(i, j) if d[a, b] < theta_c)
    da_gop, tam_gop = set(), []
    for _, a, b in cap[:L]:
        if a in da_gop or b in da_gop:
            continue
        w = dem[a] + dem[b]
        tam_gop.append((dem[a] * C[a] + dem[b] * C[b]) / max(w, 1))
        da_gop |= {a, b}
    if not tam_gop:
        return C, 0
    con_lai = [C[k] for k in range(Nc) if k not in da_gop]
    return np.array(con_lai + tam_gop), len(tam_gop)


# ---------------------------------------------------------------- chỉ số đánh giá
def mse_psnr(X, nhan, C):
    """Coi ảnh phân cụm (mỗi điểm thay bằng màu tâm) là ảnh lượng tử hoá -> MSE, PSNR."""
    mse = float(((X - C[nhan]) ** 2).mean())
    psnr = 10 * np.log10(255.0 ** 2 / mse) if mse > 0 else float("inf")
    return mse, float(psnr)


def davies_bouldin(X, nhan, C):
    """Chỉ số Davies-Bouldin (càng nhỏ càng tốt)."""
    K = len(C)
    if K < 2:
        return float("nan")
    dist = np.sqrt(khoang_cach2(X, C)[np.arange(len(X)), nhan])
    dem = np.bincount(nhan, minlength=K)
    S = np.bincount(nhan, weights=dist, minlength=K) / np.maximum(dem, 1)
    M = np.sqrt(khoang_cach2(C, C))
    np.fill_diagonal(M, np.inf)
    return float(np.max((S[:, None] + S[None, :]) / M, axis=1).mean())


def silhouette(X, nhan, mau=2000, seed=0):
    """Hệ số Silhouette trung bình trên một mẫu ngẫu nhiên (càng gần 1 càng tốt)."""
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), min(mau, len(X)), replace=False)
    Xs, ls = X[idx], nhan[idx]
    cum = np.unique(ls)
    if len(cum) < 2:
        return float("nan")
    d = np.sqrt(khoang_cach2(Xs, Xs))
    TB = np.stack([d[:, ls == c].mean(1) for c in cum], 1)  # TB khoảng cách tới từng cụm
    vi_tri = np.searchsorted(cum, ls)
    n_c = np.array([(ls == c).sum() for c in cum])
    a = TB[np.arange(len(ls)), vi_tri] * n_c[vi_tri] / np.maximum(n_c[vi_tri] - 1, 1)
    TB[np.arange(len(ls)), vi_tri] = np.inf
    b = TB.min(1)
    s = (b - a) / np.maximum(a, b)
    return float(np.nanmean(s))


if __name__ == "__main__":
    # Tự kiểm: 3 đám màu tách biệt rõ -> ISODATA phải tự tìm đúng 3 cụm
    # dù khởi tạo 1 hay 8 tâm; K-Means k=3 phải tìm đúng 3 tâm.
    rng = np.random.default_rng(1)
    that = np.array([[40, 40, 40], [200, 60, 60], [60, 200, 120]], float)
    X = np.concatenate([t + rng.normal(0, 8, (3000, 3)) for t in that])
    for k0 in (1, 8):
        r = isodata(X, K=3, k_init=k0, theta_s=15, theta_c=40, seed=0)
        assert len(r["tam"]) == 3, (k0, len(r["tam"]))
        gan = np.sqrt(khoang_cach2(that, r["tam"])).min(1)
        assert gan.max() < 3, gan
    r = kmeans(X, 3, seed=2)
    assert np.sqrt(khoang_cach2(that, r["tam"])).min(1).max() < 3
    sse = [h["sse"] for h in r["lich_su"]]
    assert all(a >= b - 1e-6 for a, b in zip(sse, sse[1:])), "SSE của K-Means phải giảm dần"
    assert davies_bouldin(X, r["nhan"], r["tam"]) < 0.3
    assert silhouette(X, r["nhan"]) > 0.8
    print("OK - tự kiểm isodata.py đạt")
