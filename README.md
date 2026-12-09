# Đề 28 – Phân cụm ảnh bằng thuật toán ISODATA

Bài tập lớn môn Xử lý ảnh và thị giác máy tính (IT3243), lớp N06, nhóm 32:
Trịnh Hoàng Thành (20231337), Bùi Huy Hùng (20231645).

Yêu cầu của đề: cài đặt bước gán cụm và cập nhật tâm, mô phỏng tách/gộp cụm, dùng histogram để phân tích các cụm, so sánh với K-Means trên cùng tập ảnh.

## Cấu trúc

| Tệp | Nội dung |
|---|---|
| `isodata.py` | K-Means, ISODATA và các chỉ số đánh giá (PSNR, Davies–Bouldin, Silhouette), tự cài bằng NumPy. Chạy trực tiếp để tự kiểm. |
| `thuc_nghiem.py` | 4 thực nghiệm, ghi hình và bảng vào `results/` |
| `thuc_nghiem_hang_loat.py` | TN5: chạy hàng loạt trên 60 ảnh (24 ảnh BSDS500 tự tải lần đầu, 6 ảnh thật của TN1, 30 ảnh tổng hợp có nhãn), ghi vào `results/hang_loat/` |
| `data/` | 3 ảnh thầy gửi trên nhóm lớp (cam, con đường, giỏ chuối) |
| `results/` | Kết quả: `phan_cum_*.png`, `histogram_*.png`, `hoi_tu_*.png`, `tn1_so_sanh.csv`, `tn2..tn4*.png`, `ket_qua.json` |
| `slide/` | Slide tiến độ giữa kỳ (HTML, PDF, PPTX) và script dựng slide |

## Chạy

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python isodata.py        # tự kiểm: in "OK - tự kiểm isodata.py đạt"
.venv/bin/python thuc_nghiem.py    # chạy 4 thực nghiệm, khoảng 1 phút
.venv/bin/python thuc_nghiem_hang_loat.py   # TN5: 60 ảnh, khoảng 3 phút
```

Ngoài 3 ảnh của thầy, tập thử dùng 3 ảnh mẫu công khai của scikit-image (coffee, chelsea, astronaut) và 1 ảnh tổng hợp có 5 vùng màu + nhiễu Gauss (có nhãn chuẩn). Ảnh được thu nhỏ còn cạnh dài 320 px.

## Demo trực tiếp

```bash
.venv/bin/python demo_web.py      # Windows: py demo_web.py
```

Mở http://127.0.0.1:8765. Tab "Chạy thử": chọn ảnh hoặc tải ảnh lên, chỉnh K, số tâm khởi tạo, θS, θC, θN, L; bấm chạy để xem ảnh gốc / K-Means / ISODATA, bảng chỉ số, bảng các vòng tách–gộp, histogram và đồ thị hội tụ. Tab "Kịch bản trình bày" hiển thị `GIOI_THIEU.md`.

## Tham số ISODATA

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| `K` | 6 | số cụm mong muốn (chỉ để định hướng tách/gộp) |
| `k_init` | 4 | số tâm khởi tạo |
| `theta_n` | 1% số điểm | cụm nhỏ hơn thì bị loại |
| `theta_s` | 25 | độ lệch chuẩn (mức màu 0–255) lớn hơn thì tách |
| `theta_c` | 30 | hai tâm gần hơn thì gộp |
| `L` | 2 | số cặp gộp tối đa mỗi vòng |

## Kết quả chính

- **Ảnh tự nhiên:** với cùng số cụm, ISODATA và K-Means cho chất lượng gần như ngang nhau (PSNR lệch ≤ 0,2 dB). ISODATA chậm hơn 1,2–3,6 lần.
- **Ảnh tổng hợp có nhãn (5 vùng):** ISODATA tự tìm đúng 5 cụm từ bất kỳ số tâm khởi tạo nào (2 đến 16), đúng 99,8% ở cả 5 lần chạy. K-Means k = 5 bị kẹt cực tiểu cục bộ 2/5 lần (60,3%, 88,9%). Với k = 3 còn 83,7%, với k = 8 còn 55,2%.
- **Số cụm do θS quyết định:** θS càng nhỏ thì càng nhiều cụm. Ảnh tổng hợp giữ 5 cụm với mọi θS từ 20 đến 40.
- **Hạn chế:** trên ảnh tự nhiên, nếu khởi tạo từ 8 tâm trở lên thì số cụm cuối tăng theo (ảnh cam 8 → 14). Màu tự nhiên thay đổi liên tục nên các tâm rải đều trên dải màu; thuật toán chỉ gộp cặp tâm gần nhau dưới θC = 30, nên khi dừng mọi cặp tâm còn lại cách nhau ít nhất 30 dù vẫn nhiều hơn khi bắt đầu từ ít tâm.

## Câu hỏi vấn đáp hay gặp

1. **ISODATA khác K-Means ở đâu?** Bước gán và cập nhật tâm giống hệt nhau. ISODATA thêm 3 việc sau mỗi vòng: tách cụm phân tán lớn, gộp cụm gần nhau, loại cụm quá nhỏ. Nhờ vậy số cụm tự thay đổi, không cần biết trước k.
2. **Khi nào tách, khi nào gộp?** Còn ít cụm (≤ K/2) hoặc ở vòng lẻ thì xét tách. Nhiều cụm (≥ 2K) hoặc ở vòng chẵn thì xét gộp. Tách khi σmax > θS và cụm đủ lớn, phân tán hơn mức trung bình D. Gộp tối đa L cặp có khoảng cách tâm < θC.
3. **Tách làm thế nào?** Lấy kênh màu có độ lệch chuẩn lớn nhất (σmax), đặt hai tâm mới z ± 0,5·σmax theo kênh đó. **Gộp:** tâm mới là trung bình có trọng số theo số điểm: (Ni·zi + Nj·zj)/(Ni + Nj).
4. **Nhóm đã phải sửa gì khi cài đặt?** Ban đầu mỗi vòng chỉ gán và cập nhật một lần. Hai tâm vừa tách chưa kịp xa nhau thì vòng sau đã bị gộp lại, nên thuật toán dao động mãi không dừng. Nhóm sửa bằng cách lặp gán–cập nhật tới khi tâm dịch < 0,2 (giống tiêu chí `cv2.kmeans` trong slide) rồi mới xét tách/gộp. Thuật toán dừng khi 2 vòng liền không tách, gộp hay loại cụm nào.
5. **Đánh giá bằng gì khi ảnh thật không có nhãn?**
   - **PSNR** giữa ảnh gốc và ảnh thay mỗi điểm bằng màu tâm cụm.
   - **Davies–Bouldin:** càng nhỏ thì cụm càng gọn và tách xa nhau.
   - **Silhouette:** càng gần 1 thì càng tốt; tính trên 2.000 điểm lấy ngẫu nhiên.

   Riêng ảnh tổng hợp có nhãn thì đo độ chính xác, ghép cụm với vùng chuẩn bằng thuật toán Hungary.
6. **Histogram dùng để làm gì?** Vẽ histogram mức xám, tô mỗi phần theo màu tâm cụm, để thấy mỗi cụm chiếm dải sáng nào. Hai cụm chồng lên nhau trên histogram mức xám thì khác nhau về sắc màu chứ không phải về độ sáng.
7. **Vì sao so sánh với K-Means ở cùng K\*?** Để công bằng. Nếu cho K-Means một k khác thì khác biệt có thể đến từ số cụm chứ không phải từ thuật toán.
