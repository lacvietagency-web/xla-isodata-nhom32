# MỞ ĐẦU

## Giới thiệu tổng quan môn học

Xử lý ảnh và thị giác máy tính (mã học phần IT3243) là học phần chuyên ngành của Khoa Công nghệ thông tin, Trường Đại học Công nghệ Đông Á. Học phần trang bị cho sinh viên cách biểu diễn ảnh số trên máy tính và các nhóm kỹ thuật xử lý ảnh cơ bản: biến đổi điểm ảnh và histogram, lọc ảnh, phát hiện biên, phân vùng ảnh, nén ảnh, rồi tới các bài toán của thị giác máy tính như nhận dạng đối tượng.

Điểm chung của các kỹ thuật này là coi ảnh như một ma trận số và biến đổi ma trận đó để làm rõ thông tin cần dùng. Vì vậy phần lớn bài thực hành của học phần được làm bằng Python với các thư viện NumPy và OpenCV. Sinh viên vừa phải hiểu công thức, vừa phải tự cài đặt được thuật toán và đánh giá kết quả trên ảnh thật.

Hình thức thi kết thúc học phần là bài tập lớn theo nhóm, có vấn đáp. Mỗi nhóm nhận một đề tài trong bộ 42 đề, phải tự cài đặt ít nhất một thuật toán cốt lõi về xử lý, phân tích hoặc nhận dạng ảnh, làm thực nghiệm có so sánh, viết báo cáo và đưa mã nguồn lên GitHub.

## Giới thiệu tổng quan đề tài

### Lý do chọn đề tài

Phân vùng ảnh là bước chia ảnh thành các vùng có cùng tính chất như màu sắc, độ sáng hay kết cấu. Đây là bước tiền xử lý của nhiều ứng dụng: tách khối u trong ảnh y tế, tách làn đường và biển báo cho xe tự hành, phát hiện lỗi sản phẩm trên dây chuyền [15]. Một cách phân vùng đơn giản và dễ cài đặt là phân cụm điểm ảnh theo màu: gom các điểm ảnh có màu gần nhau vào cùng một cụm, mỗi cụm tạo thành một vùng.

Thuật toán phân cụm hay được dạy nhất là K-Means. K-Means có nhược điểm là phải cho trước số cụm k, trong khi với ảnh tự nhiên người dùng thường không biết ảnh nên có bao nhiêu vùng màu. ISODATA (Iterative Self-Organizing Data Analysis Technique) giữ nguyên hai bước của K-Means nhưng thêm cơ chế tách, gộp và loại cụm, nhờ đó số cụm tự điều chỉnh qua các vòng lặp [1], [2]. Bài giảng Chương 6 của học phần giới thiệu cả hai thuật toán [15]. Đề tài này giúp nhóm hiểu kỹ ISODATA qua việc tự cài đặt và đo xem cơ chế tự điều chỉnh số cụm đem lại lợi ích gì so với K-Means.

### Yêu cầu của đề tài

Đề 28 trong bộ đề thi kết thúc học phần có tên "Phân cụm ảnh bằng thuật toán ISODATA", với yêu cầu: *cài đặt các bước gán cụm và cập nhật tâm; mô phỏng cơ chế tách hoặc gộp cụm ở mức cơ bản; kết hợp histogram để phân tích các cụm và so sánh với K-Means trên cùng tập ảnh.* Nhóm tách yêu cầu này thành bốn việc cụ thể ở Bảng[yeucau].

**Bảng[yeucau]: Các yêu cầu của đề 28 và cách nhóm thực hiện**

| STT | Yêu cầu của đề | Nhóm thực hiện | Trình bày ở |
| :---: | :--- | :--- | :--- |
| 1 | Cài đặt bước gán cụm và cập nhật tâm | Tự viết bằng NumPy, tính khoảng cách Euclid trên giá trị màu (R, G, B) cho cả ma trận điểm ảnh một lần | Mục 2.4 |
| 2 | Mô phỏng tách hoặc gộp cụm | Cài đủ ba cơ chế: tách cụm phân tán lớn, gộp hai cụm gần nhau, loại cụm quá nhỏ; ghi lại sự kiện ở từng vòng | Mục 2.6 |
| 3 | Kết hợp histogram để phân tích cụm | Histogram mức xám tô theo màu từng cụm, cho cả ISODATA và K-Means | Mục 2.7, 3.5 |
| 4 | So sánh với K-Means trên cùng tập ảnh | Tự viết K-Means; chạy cả hai thuật toán trên 7 ảnh, sau đó chạy hàng loạt trên 60 ảnh, mỗi ảnh 5 lần khởi tạo; đo PSNR, Davies–Bouldin, Silhouette, thời gian và độ chính xác khi có nhãn | Chương 3 |

### Mục tiêu và phạm vi

Mục tiêu của đề tài:

- Tự cài đặt K-Means và ISODATA bằng NumPy, không dùng hàm phân cụm có sẵn như `cv2.kmeans` hay thư viện học máy.
- Xây dựng chương trình thực nghiệm chạy lại được bằng một lệnh, ghi đủ hình và bảng số liệu.
- So sánh hai thuật toán trên cùng tập ảnh và chỉ ra khi nào cơ chế tự điều chỉnh số cụm của ISODATA có ích.
- Làm một trang web demo để chạy thử với ảnh bất kỳ và thay đổi tham số trực tiếp khi vấn đáp.

Phạm vi: đặc trưng của mỗi điểm ảnh chỉ gồm ba giá trị màu R, G, B, không dùng toạ độ điểm ảnh hay đặc trưng kết cấu. Ảnh được thu nhỏ về cạnh dài 320 điểm ảnh để thực nghiệm chạy nhanh. Đánh giá độ chính xác theo nhãn chỉ làm trên ảnh tổng hợp có nhãn chuẩn; với ảnh tự nhiên, nhóm dùng các chỉ số không cần nhãn.

## Thành viên nhóm và phân công công việc

Nhóm 32 gồm hai thành viên, thuộc lớp học phần Xử lý ảnh và thị giác máy tính N06. Phân công chi tiết ở Bảng[phancong].

**Bảng[phancong]: Thành viên nhóm và phân công công việc**

| STT | Họ và tên | MSSV | Vai trò | Công việc được giao |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Trịnh Hoàng Thành | 20231337 | Trưởng nhóm | Cài đặt ISODATA: gán cụm, cập nhật tâm, tách, gộp, loại cụm và điều kiện dừng; thực nghiệm số tâm khởi tạo, ngưỡng tách và ảnh tổng hợp có nhãn (TN2, TN3, TN4); làm web demo; viết Chương 2, Chương 3; đưa mã nguồn lên GitHub |
| 2 | Bùi Huy Hùng | 20231645 | Thành viên | Tìm hiểu cơ sở lý thuyết; cài đặt K-Means và các chỉ số đánh giá (PSNR, Davies–Bouldin, Silhouette, độ chính xác); chuẩn bị tập ảnh; phân tích histogram; thực nghiệm so sánh trên cùng tập ảnh (TN1); viết Mở đầu, Chương 1 |
| | Cả nhóm | | | Thống nhất tham số, kiểm tra chéo kết quả, viết Kết luận, chuẩn bị nội dung trình bày |

Tiến độ: nhóm báo cáo tiến độ giữa kỳ ngày 17/11/2026 với phần cài đặt đã chạy được và kết quả thực nghiệm sơ bộ; buổi 21/11/2026 trình bày và chạy thử trên lớp. Nửa sau học kỳ nhóm mở rộng thực nghiệm, làm web demo và viết báo cáo này.

## Bố cục báo cáo

Ngoài Mở đầu và Kết luận, báo cáo gồm ba chương:

- Chương 1. Cơ sở lý thuyết: biểu diễn ảnh màu, phân vùng ảnh bằng phân cụm, thuật toán K-Means và ISODATA, histogram và các chỉ số đánh giá phân cụm, công cụ lập trình.
- Chương 2. Xây dựng chương trình: bài toán và chức năng, sơ đồ khối, cách cài đặt từng bước của hai thuật toán, phân tích histogram, chỉ số đánh giá, chương trình thực nghiệm và web demo.
- Chương 3. Thực nghiệm: môi trường, tập dữ liệu, năm thực nghiệm so sánh (trong đó một thực nghiệm chạy hàng loạt trên 60 ảnh) và phân tích kết quả.

Phụ lục gồm đường dẫn mã nguồn trên GitHub, hướng dẫn chạy chương trình và mã nguồn phần lõi thuật toán.
