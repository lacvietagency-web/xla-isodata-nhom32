# PHỤ LỤC

## Phụ lục A. Mã nguồn và hướng dẫn chạy

Toàn bộ mã nguồn, ảnh dữ liệu và kết quả thực nghiệm của nhóm được đưa lên GitHub tại:

{{GITHUB}}

**Bảng[pl_tep]: Các tệp trong kho mã nguồn**

| Tệp, thư mục | Nội dung |
| :--- | :--- |
| `isodata.py` | K-Means, ISODATA và các chỉ số đánh giá, tự cài đặt bằng NumPy; chạy trực tiếp để tự kiểm |
| `thuc_nghiem.py` | Bốn thực nghiệm TN1 đến TN4, ghi hình và bảng vào `results/` |
| `thuc_nghiem_hang_loat.py` | TN5: chạy hàng loạt trên 60 ảnh, ghi vào `results/hang_loat/` |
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
.venv/bin/python thuc_nghiem_hang_loat.py   # TN5: 60 ảnh, khoảng 3 phút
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

## Phụ lục D. Kết quả thực nghiệm 5 trên từng ảnh

Các hình dưới đây là 40 ảnh còn lại của TN5 (seed 0). Bảng[pl_tn5] ghi kết quả của 30 ảnh thật, mỗi ô là trung bình 5 seed; K-Means chạy với k = K* của cùng seed. Khi K* khác nhau giữa các seed, cột K* ghi cả hai giá trị gặp được. Số in đậm là bên tốt hơn khi hai bên chênh nhau trên 0,01. Thời gian tính bằng giây.

![Hình: TN5, ảnh thật 11 đến 20: ảnh gốc, K-Means và ISODATA](IMG/res/tn5_luoi_that_2.png "pl_tn5that2")

![Hình: TN5, ảnh thật 21 đến 30: ảnh gốc, K-Means và ISODATA](IMG/res/tn5_luoi_that_3.png "pl_tn5that3")

![Hình: TN5, ảnh tổng hợp 11 đến 20: ISODATA và K-Means k = 5](IMG/res/tn5_luoi_tong_hop_2.png "pl_tn5th2")

![Hình: TN5, ảnh tổng hợp 21 đến 30: ISODATA và K-Means k = 5](IMG/res/tn5_luoi_tong_hop_3.png "pl_tn5th3")

<div style="break-before: page"></div>

**Bảng[pl_tn5]: Kết quả TN5 trên từng ảnh thật (ISO: ISODATA, KM: K-Means)**

| Ảnh | K* | PSNR ISO | PSNR KM | DB ISO | DB KM | Sil ISO | Sil KM | Thời gian ISO | Thời gian KM |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ảnh cam | 8 | 25,89 | 25,89 | 0,866 | **0,856** | 0,340 | **0,353** | 1,02 | 0,35 |
| Ảnh con đường | 5 | 23,63 | 23,63 | 0,740 | 0,741 | 0,422 | 0,420 | 0,18 | 0,12 |
| Ảnh giỏ chuối | 10 | **25,90** | 25,70 | 0,737 | 0,734 | **0,461** | 0,432 | 0,77 | 0,21 |
| Coffee | 5 | 23,60 | **23,68** | **0,582** | 0,634 | 0,500 | 0,499 | 0,22 | 0,19 |
| Chelsea | 5 | 26,37 | 26,37 | 0,770 | 0,771 | 0,385 | 0,383 | 0,24 | 0,14 |
| Astronaut | 11, 12 | 25,73 | **25,78** | 0,795 | **0,754** | 0,509 | 0,506 | 1,41 | 0,49 |
| BSDS 100007 | 4 | 25,65 | 25,65 | 0,631 | 0,632 | 0,517 | 0,516 | 0,17 | 0,13 |
| BSDS 100039 | 5 | 24,18 | 24,18 | 0,700 | 0,701 | 0,442 | 0,442 | 0,25 | 0,11 |
| BSDS 100099 | 4 | 24,84 | 24,84 | 0,673 | 0,673 | 0,518 | 0,518 | 0,11 | 0,07 |
| BSDS 10081 | 4, 5 | **24,80** | 24,44 | **0,576** | 0,600 | **0,587** | 0,568 | 0,12 | 0,07 |
| BSDS 101027 | 5, 6 | 23,28 | **23,34** | **0,650** | 0,676 | **0,534** | 0,501 | 0,26 | 0,13 |
| BSDS 101084 | 11 | **25,13** | 24,86 | **0,787** | 0,807 | 0,402 | 0,395 | 0,88 | 0,38 |
| BSDS 102062 | 10 | 25,85 | 25,86 | 0,987 | **0,977** | 0,349 | 0,353 | 1,30 | 0,42 |
| BSDS 103006 | 4 | 24,28 | 24,28 | 0,578 | 0,578 | 0,559 | 0,559 | 0,15 | 0,11 |
| BSDS 103029 | 6 | 28,45 | 28,45 | 0,761 | 0,756 | 0,432 | 0,430 | 1,88 | 0,26 |
| BSDS 103078 | 4 | 22,93 | 22,93 | 0,632 | 0,633 | 0,519 | 0,519 | 0,14 | 0,09 |
| BSDS 104010 | 9 | **27,19** | 27,17 | **0,794** | 0,814 | **0,356** | 0,340 | 0,70 | 0,27 |
| BSDS 104055 | 7 | 25,35 | **25,61** | **0,680** | 0,721 | **0,444** | 0,433 | 0,55 | 0,15 |
| BSDS 105027 | 4 | 27,99 | 27,99 | 0,639 | 0,639 | 0,466 | 0,466 | 0,15 | 0,11 |
| BSDS 106005 | 6 | **26,69** | 26,52 | 0,627 | 0,618 | **0,536** | 0,524 | 0,41 | 0,18 |
| BSDS 106047 | 7 | 28,45 | 28,45 | 0,668 | 0,673 | 0,438 | 0,435 | 0,99 | 0,25 |
| BSDS 107014 | 4 | 24,45 | 24,45 | 0,782 | 0,782 | 0,411 | 0,411 | 0,15 | 0,11 |
| BSDS 107045 | 4, 5 | **25,90** | 25,50 | **0,706** | 0,801 | **0,463** | 0,417 | 0,13 | 0,09 |
| BSDS 107072 | 4 | 25,22 | 25,22 | 0,656 | 0,656 | 0,484 | 0,484 | 0,14 | 0,10 |
| BSDS 108004 | 5 | 25,75 | **25,89** | **0,775** | 0,793 | **0,422** | 0,386 | 0,23 | 0,16 |
| BSDS 108036 | 5 | 25,69 | 25,69 | 0,653 | 0,657 | 0,486 | 0,477 | 0,27 | 0,23 |
| BSDS 108069 | 7 | 27,63 | **27,64** | 0,712 | 0,708 | **0,435** | 0,418 | 0,73 | 0,27 |
| BSDS 109055 | 7 | **28,61** | 28,60 | 0,704 | 0,708 | 0,431 | 0,425 | 1,34 | 0,35 |
| BSDS 112056 | 4 | 26,52 | 26,52 | 0,641 | 0,640 | 0,469 | 0,470 | 0,17 | 0,13 |
| BSDS 112090 | 4 | 24,30 | 24,30 | 0,714 | 0,714 | 0,443 | 0,443 | 0,14 | 0,09 |
