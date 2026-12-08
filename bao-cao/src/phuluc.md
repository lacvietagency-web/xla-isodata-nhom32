# PHỤ LỤC

## Phụ lục A. Mã nguồn và hướng dẫn chạy

Toàn bộ mã nguồn, ảnh dữ liệu và kết quả thực nghiệm của nhóm được đưa lên GitHub tại:

**{{GITHUB}}**

**Bảng[pl_tep]: Các tệp trong kho mã nguồn**

| Tệp, thư mục | Nội dung |
| :--- | :--- |
| `isodata.py` | K-Means, ISODATA và các chỉ số đánh giá, tự cài đặt bằng NumPy; chạy trực tiếp để tự kiểm |
| `thuc_nghiem.py` | Bốn thực nghiệm TN1 đến TN4, ghi hình và bảng vào `results/` |
| `demo_web.py` | Trang web demo chạy thử với ảnh bất kỳ |
| `data/` | Ba ảnh giảng viên cung cấp (cam, con đường, giỏ chuối) |
| `results/` | Kết quả thực nghiệm: hình phân cụm, histogram, đồ thị hội tụ, `tn1_so_sanh.csv`, `ket_qua.json` |
| `requirements.txt` | Danh sách thư viện và phiên bản |

Cách chạy (Python 3.12):

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python isodata.py        # tự kiểm, in: OK - tự kiểm isodata.py đạt
.venv/bin/python thuc_nghiem.py    # chạy 4 thực nghiệm, khoảng 1 phút
.venv/bin/python demo_web.py       # web demo tại http://127.0.0.1:8765
```

Trên Windows thay `.venv/bin/python` bằng `.venv\Scripts\python`.

## Phụ lục B. Mã nguồn phần lõi thuật toán

Dưới đây là phần thuật toán trong tệp `isodata.py`: gán cụm, cập nhật tâm, K-Means, ISODATA cùng hai hàm tách và gộp cụm. Giá trị mặc định trong khai báo hàm `isodata()` (θS = 18, θC = 25) khác bộ tham số dùng trong thực nghiệm; `thuc_nghiem.py` truyền đúng bộ tham số ở mục 3.3 (θS = 25, θC = 30).

{{CODE:isodata.py:18:185}}

## Phụ lục C. Kết quả trên các ảnh còn lại

Các hình dưới đây là kết quả ở seed 0 với tham số mặc định, cho những ảnh chưa đưa vào Chương 3.

![Hình: Ảnh cam: ảnh gốc, K-Means k = 8 và ISODATA K* = 8](IMG/res/phan_cum_anhcam.png "pl_cam")

![Hình: Ảnh con đường: ảnh gốc, K-Means k = 5 và ISODATA K* = 5](IMG/res/phan_cum_anhconduong.png "pl_conduong")

![Hình: Ảnh coffee: ảnh gốc, K-Means k = 5 và ISODATA K* = 5](IMG/res/phan_cum_coffee.png "pl_coffee")

![Hình: Ảnh chelsea: ảnh gốc, K-Means k = 5 và ISODATA K* = 5](IMG/res/phan_cum_chelsea.png "pl_chelsea")

![Hình: Histogram mức xám tô theo cụm của ảnh cam](IMG/res/histogram_anhcam.png "pl_hcam")

![Hình: Histogram mức xám tô theo cụm của ảnh coffee](IMG/res/histogram_coffee.png "pl_hcoffee")

![Hình: Histogram mức xám tô theo cụm của ảnh chelsea](IMG/res/histogram_chelsea.png "pl_hchelsea")

![Hình: Histogram mức xám tô theo cụm của ảnh astronaut](IMG/res/histogram_astronaut.png "pl_hastro")

![Hình: Quá trình hội tụ ISODATA trên ảnh astronaut](IMG/res/hoi_tu_astronaut.png "pl_hoitu")
