# Kịch bản trình bày – Nhóm 32 · Đề 28

**Phân cụm ảnh bằng thuật toán ISODATA, so sánh với K-Means.** Thời lượng khoảng 8–10 phút. Chữ nghiêng là thao tác, còn lại là lời nói.

## 1. Mở đầu (khoảng 30 giây)

> Em chào thầy ạ. Em là Trịnh Hoàng Thành, nhóm 32, nhóm em gồm em và bạn Bùi Huy Hùng. Nhóm em làm đề 28: phân cụm ảnh bằng thuật toán ISODATA và so sánh với K-Means trên cùng một tập ảnh. Em xin trình bày bài toán, mô hình hệ thống nhóm em xây dựng, chạy thử trực tiếp, rồi đến kết quả thực nghiệm ạ.

## 2. Bài toán (khoảng 1 phút)

> Phân cụm ảnh là gom các điểm ảnh có màu giống nhau thành từng nhóm. Mỗi điểm ảnh được coi là một vector ba thành phần R, G, B, và khoảng cách giữa hai điểm là khoảng cách Euclid trên giá trị màu, giống như trong slide 6.2 của thầy.
>
> K-Means có hai bước là gán cụm và cập nhật tâm, nhưng phải cho trước số cụm k, và kết quả phụ thuộc vào tâm khởi tạo. ISODATA giữ nguyên hai bước đó, rồi thêm ba cơ chế: tách cụm quá phân tán, gộp hai cụm quá gần nhau và loại cụm quá nhỏ. Nhờ vậy số cụm tự điều chỉnh qua các vòng lặp.
>
> Đề 28 yêu cầu bốn việc: cài đặt gán cụm và cập nhật tâm, mô phỏng tách và gộp cụm, dùng histogram để phân tích các cụm, và so sánh với K-Means trên cùng tập ảnh. Nhóm em đã làm đủ cả bốn việc.

## 3. Mô hình hệ thống (khoảng 3 phút)

> Hệ thống của nhóm em đi theo luồng: ảnh vào, tiền xử lý, đưa về ma trận điểm ảnh, chạy ISODATA, xuất ảnh phân cụm. Song song với đó, cùng tập ảnh được chạy K-Means để đối chứng. Cuối cùng là khối đánh giá bằng chỉ số và khối phân tích bằng histogram. Bảng dưới đây là từng khối, thuật toán dùng ở khối đó và vị trí trong mã nguồn ạ.

| Khối | Làm gì | Thuật toán, công thức | Vị trí trong code |
|---|---|---|---|
| 1. Đọc và tiền xử lý | Đọc ảnh, đổi BGR sang RGB, thu nhỏ cạnh dài còn 320 px cho chạy nhanh | `cv2.imread`, `cv2.resize` nội suy INTER_AREA | `thuc_nghiem.py` – `thu_nho()` |
| 2. Vector hoá | Ảnh H×W×3 thành ma trận N×3, mỗi hàng là một điểm ảnh | `reshape` của NumPy | `isodata.py` |
| 3. Khởi tạo | Chọn ngẫu nhiên k_init điểm ảnh làm tâm ban đầu (có seed để lặp lại được) | Chọn ngẫu nhiên không lặp | `isodata()` |
| 4. Gán cụm | Mỗi điểm ảnh về tâm gần nhất | Euclid bình phương, tính một lần cho cả ma trận: ‖x − c‖² = ‖x‖² − 2x·c + ‖c‖², rồi `argmin` | `khoang_cach2()`, `gan_cum()` |
| 5. Cập nhật tâm | Tâm mới bằng trung bình các điểm trong cụm; cụm rỗng giữ tâm cũ | Trung bình cộng (`bincount`, `add.at`) | `cap_nhat_tam()` |
| 6. Loại cụm nhỏ | Cụm có ít hơn θN điểm (1% số điểm ảnh) bị bỏ, điểm được gán lại | So số lượng với θN | `isodata()` |
| 7. Tách cụm | Tính độ lệch chuẩn theo từng kênh R, G, B. Nếu σmax > θS và cụm đủ lớn, phân tán hơn mức trung bình thì tách thành 2 tâm | z± = z ± 0,5·σmax theo kênh có σ lớn nhất | `_tach()` |
| 8. Gộp cụm | Các cặp tâm cách nhau nhỏ hơn θC, gộp tối đa L = 2 cặp mỗi vòng, cặp gần nhất trước | Tâm mới là trung bình có trọng số: (Ni·zi + Nj·zj) / (Ni + Nj) | `_gop()` |
| 9. Điều khiển vòng lặp | Ít cụm (≤ K/2) hoặc vòng lẻ thì xét tách; nhiều cụm (≥ 2K) hoặc vòng chẵn thì xét gộp. Mỗi vòng lặp gán – cập nhật tới khi tâm dịch < 0,2. Dừng khi 2 vòng liền không tách, gộp hay loại | Quy tắc ISODATA của Ball & Hall | `isodata()` |
| 10. Ảnh kết quả | Thay mỗi điểm ảnh bằng màu tâm cụm của nó | Tra màu theo nhãn | `anh_cum()` |
| 11. Đối chứng K-Means | K-Means tự cài, khởi tạo ngẫu nhiên như slide 6.2.1, chạy với đúng số cụm K* mà ISODATA tìm ra | Thuật toán Lloyd | `kmeans()` |
| 12. Phân tích histogram | Histogram mức xám của ảnh, mỗi cột tô theo màu tâm cụm để thấy cụm nào chiếm dải sáng nào | Y = 0,299R + 0,587G + 0,114B | `ve_histogram()` |
| 13. Đánh giá | PSNR giữa ảnh gốc và ảnh phân cụm; chỉ số Davies–Bouldin; hệ số Silhouette trên 2.000 điểm mẫu; độ chính xác trên ảnh có nhãn chuẩn | PSNR = 10·log10(255² / MSE); ghép cụm với nhãn bằng thuật toán Hungary | `mse_psnr()`, `davies_bouldin()`, `silhouette()`, `do_chinh_xac()` |

> Toàn bộ phần thuật toán nhóm em tự viết bằng NumPy, không gọi `cv2.kmeans` hay thư viện học máy. OpenCV chỉ dùng để đọc và thu nhỏ ảnh, Matplotlib để vẽ hình, còn SciPy chỉ dùng hàm ghép cặp Hungary khi chấm độ chính xác.
>
> Có một điểm nhóm em phải sửa khi cài đặt. Lúc đầu mỗi vòng chỉ gán cụm một lần, nên hai tâm vừa tách ra chưa kịp xa nhau thì vòng sau đã bị gộp lại, và thuật toán dao động mãi. Nhóm em sửa bằng cách lặp gán và cập nhật cho tới khi tâm ổn định rồi mới xét tách, gộp. Sau khi sửa, thuật toán hội tụ sau khoảng 2 đến 10 vòng.

## 4. Chạy thử trực tiếp (khoảng 3 phút)

*Bấm đúp `2_MO_GIAO_DIEN.bat`, trình duyệt tự mở, tab “Chạy thử 1 ảnh”. Mẹo: nếu muốn chạy trực tiếp 60 ảnh, sang tab “Chạy 60 ảnh (TN5)” bấm “Chạy lại 60 ảnh” ngay từ đầu buổi rồi quay lại đây; máy chạy nền 3 đến 5 phút, tới Lần 4 là xong.*

**Lần 1 – ảnh tổng hợp có nhãn chuẩn.** *Chọn “Ảnh tổng hợp 5 vùng”, giữ tham số mặc định, bấm Chạy.*

> Đây là ảnh nhóm em tự tạo, có 5 vùng màu và nhiễu, nên biết trước đáp án là 5 cụm. Khởi tạo 4 tâm, ISODATA tự tìm ra đúng 5 cụm, đúng 99,8% điểm ảnh. Bảng bên phải là từng vòng lặp: vòng nào tách, vòng nào gộp, số cụm thay đổi thế nào.

*Đổi “Số tâm ban đầu” thành 12, bấm Chạy.*

> Khởi tạo 12 tâm, thuật toán gộp dần và vẫn về đúng 5 cụm.

*Nhập “k cho K-Means” = 8, tick ô “Tô mỗi cụm một màu”, bấm Chạy.*

> Còn K-Means thì phải tự đoán k. Đoán thừa thành 8 thì nó xé nền nhiễu ra nhiều cụm lốm đốm, thầy thấy rõ khi tô mỗi cụm một màu, độ chính xác chỉ còn khoảng 55%. Đây là ưu điểm chính của ISODATA.

*Bỏ tick “Tô mỗi cụm một màu” trước khi sang ảnh thật.*

**Lần 2 – ảnh thầy gửi.** *Xoá ô “k cho K-Means”, chọn “Ảnh giỏ chuối”, bấm Chạy.*

> Với ảnh thật, ISODATA tìm ra 10 cụm. Khi cùng số cụm, ảnh của K-Means và ISODATA gần giống nhau, vì phần cuối của ISODATA chính là các bước của K-Means.

*Đổi θS thành 35, θC thành 40, bấm Chạy.*

> Tăng ngưỡng tách θS thì số cụm giảm còn 5. Ảnh tự nhiên không có “số cụm đúng”, nên thay vì đoán k, ISODATA cho mình chọn θS, tức là độ lệch màu chấp nhận được trong một cụm, tính bằng đơn vị mức màu 0 đến 255.

**Lần 3 – histogram.** *Kéo xuống phần histogram.*

> Đây là histogram mức xám, mỗi cột được tô theo màu tâm cụm. Nhìn vào đây thấy mỗi cụm chiếm một dải sáng. Chỗ hai cụm chồng lên nhau là hai cụm khác nhau về sắc màu chứ không khác về độ sáng.

**Lần 4 – chạy hàng loạt 60 ảnh, phần thầy yêu cầu bổ sung.** *Sang tab “Chạy 60 ảnh (TN5)”.*

> Ở buổi giữa kỳ thầy nhận xét chạy ít ảnh thì kết quả hai thuật toán trông tương đồng. Nhóm em bổ sung thực nghiệm 5: chạy một lần 60 ảnh, mỗi ảnh 5 lần khởi tạo khác nhau. Gồm 30 ảnh thật, là 6 ảnh cũ và 24 ảnh của bộ ảnh chuẩn BSDS500, và 30 ảnh tổng hợp có đáp án, mỗi ảnh 3 đến 7 vùng màu.

*Chỉ vào bảng tóm tắt trên cùng.*

> Với ảnh thật, ISODATA tự chọn số cụm từ 4 đến 11 tùy ảnh. Cho K-Means cùng số cụm đó thì 26 trên 30 ảnh có PSNR lệch không quá 0,2 dB. Vì vậy nhìn bằng mắt hai bên gần như giống nhau, đúng như thầy nhận xét, nên phải dựa vào số liệu. ISODATA chậm hơn trung bình 2,28 lần.
>
> Với ảnh tổng hợp có đáp án thì khác biệt rõ: ISODATA tìm đúng số vùng 150 trên 150 lần chạy, đúng trung bình 99,93%. K-Means dù được cho đúng số vùng chỉ 74 trên 150 lần đạt từ 99% trở lên, còn lại kẹt cực tiểu cục bộ. Nếu cho K-Means cùng k bằng 5 cho mọi ảnh thì chỉ 15 trên 150 lần đạt.

*Kéo xuống lưới ảnh tổng hợp.*

> Ở lưới này thầy thấy K-Means bị lốm đốm hoặc gộp nhầm hai vùng, còn ISODATA ra đúng các vùng. Bảng bên phải là số liệu từng ảnh thật.

## 5. Kết quả thực nghiệm (khoảng 1 phút)

> Nhóm em chạy 4 thực nghiệm trên 7 ảnh: 3 ảnh thầy gửi, 3 ảnh mẫu công khai của thư viện scikit-image và 1 ảnh tổng hợp có nhãn. Mỗi ảnh chạy 5 lần với 5 cách khởi tạo khác nhau.

- **Ảnh tự nhiên:** cùng số cụm thì PSNR, Davies–Bouldin, Silhouette của hai thuật toán gần như bằng nhau (PSNR lệch không quá 0,2 dB). ISODATA chậm hơn K-Means 1,2 đến 3,6 lần vì phải chạy nhiều vòng tách, gộp.
- **Ảnh có nhãn 5 vùng:**
  - ISODATA đúng 99,8% ở cả 5 lần chạy, khởi tạo 2 hay 16 tâm đều về 5 cụm.
  - K-Means dù biết đúng k = 5 vẫn kẹt cực tiểu cục bộ 2 trong 5 lần (60,3% và 88,9%).
  - K-Means đoán k = 3 còn 83,7%, đoán k = 8 còn 55,2%.
- **Ngưỡng tách θS:** θS càng nhỏ thì càng nhiều cụm. Ảnh tổng hợp giữ đúng 5 cụm với mọi θS từ 20 đến 40.
- **Chạy hàng loạt 60 ảnh (TN5, tab “Chạy 60 ảnh”, 3 đến 5 phút):** chạy ít ảnh thì kết quả hai thuật toán trông giống nhau, nên nhóm em chạy thêm 30 ảnh thật (24 ảnh BSDS500 + 6 ảnh trên) và 30 ảnh tổng hợp có 3 đến 7 vùng, mỗi ảnh 5 lần.
  - Ảnh thật: ISODATA tự chọn từ 4 đến 11 cụm tuỳ ảnh; cùng số cụm thì 26/30 ảnh PSNR lệch không quá 0,2 dB; ISODATA chậm hơn trung bình 2,3 lần.
  - Ảnh tổng hợp: ISODATA tìm đúng số vùng cả 150/150 lần (đúng 99,93%). K-Means biết đúng k chỉ 74/150 lần đạt từ 99%, dùng chung k = 5 chỉ 15/150 lần.

## 6. Hạn chế và hướng phát triển (khoảng 30 giây)

> Hạn chế nhóm em thấy được: với ảnh tự nhiên, nếu khởi tạo từ 8 tâm trở lên thì bước gộp, mỗi vòng chỉ gộp tối đa 2 cặp, không kịp giảm số cụm. Ngoài ra ISODATA chậm hơn và nhiều tham số hơn K-Means.
>
> Hướng tiếp theo: dùng nhãn do người vẽ của BSDS500 để đo độ chính xác trên ảnh tự nhiên, thử không gian màu Lab và HSV, thêm toạ độ điểm ảnh vào đặc trưng, và cải tiến bước gộp. Em xin hết phần trình bày, mong thầy góp ý ạ.

## 7. Câu thầy có thể hỏi

| Câu hỏi | Trả lời ngắn |
|---|---|
| ISODATA khác K-Means chỗ nào? | Hai bước gán và cập nhật giống hệt. ISODATA thêm tách, gộp, loại cụm nên số cụm tự thay đổi, không cần biết trước k. |
| Tách cụm làm thế nào? | Tính độ lệch chuẩn theo từng kênh màu, lấy kênh có σ lớn nhất, đặt 2 tâm mới lệch về hai phía 0,5·σmax theo kênh đó. |
| Gộp cụm làm thế nào? | Tìm các cặp tâm cách nhau nhỏ hơn θC, gộp cặp gần nhất trước, tối đa L cặp mỗi vòng. Tâm mới là trung bình có trọng số theo số điểm. |
| Khi nào dừng? | Khi 2 vòng liền không có tách, gộp hay loại cụm nào (một vòng xét tách, một vòng xét gộp), hoặc hết số vòng tối đa. |
| Sao so sánh K-Means ở cùng K*? | Để công bằng. Cho K-Means một k khác thì khác biệt có thể do số cụm, không phải do thuật toán. |
| Không có nhãn thì đánh giá bằng gì? | PSNR giữa ảnh gốc và ảnh phân cụm, Davies–Bouldin (càng nhỏ càng tốt), Silhouette (càng gần 1 càng tốt). Riêng ảnh tổng hợp có nhãn thì đo độ chính xác. |
| Thuật toán Hungary dùng để làm gì? | Nhãn cụm do thuật toán đặt tuỳ ý (cụm 0, 1, 2…), nên phải ghép mỗi cụm với một vùng chuẩn sao cho số điểm khớp là lớn nhất, rồi mới tính độ chính xác. |
| Độ phức tạp? | Mỗi lần gán cụm tốn khoảng N·K·3 phép tính. Với khoảng 77 nghìn điểm ảnh và K tới 16, mỗi lần chạy dưới 2 giây. |
| Sao thu nhỏ ảnh còn 320 px? | Để chạy nhanh. Tâm học được trên ảnh nhỏ vẫn gán được cho ảnh gốc độ phân giải đầy đủ, như ảnh trên trang bìa slide. |
| θS chọn thế nào? | Là độ lệch màu chấp nhận được trong một cụm. Nhóm em chọn θS = 25, θC = 30 qua thực nghiệm 3: số cụm khoảng 5 đến 11, ảnh phân cụm vẫn giữ được chi tiết. |
| Sao không dùng `cv2.kmeans`? | Đề yêu cầu tự cài đặt thuật toán cốt lõi. Nhóm em tự viết cả K-Means và ISODATA bằng NumPy, chỉ dùng OpenCV để đọc và thu nhỏ ảnh. |
