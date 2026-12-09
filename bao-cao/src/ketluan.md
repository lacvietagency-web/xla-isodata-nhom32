# KẾT LUẬN

## Kết quả đạt được

Đề tài đã hoàn thành đủ bốn yêu cầu của đề 28:

1. Gán cụm và cập nhật tâm: nhóm tự cài đặt bằng NumPy, tính khoảng cách cho cả ma trận điểm ảnh trong một phép toán. Phần này dùng chung cho K-Means và ISODATA.
2. Tách và gộp cụm: cài đặt đủ ba cơ chế tách cụm phân tán lớn, gộp cặp tâm gần nhau, loại cụm quá nhỏ, có ghi lại sự kiện ở từng vòng. Trong quá trình cài đặt, nhóm phát hiện và sửa lỗi dao động tách và gộp bằng vòng gán và cập nhật bên trong mỗi vòng ISODATA.
3. Phân tích cụm bằng histogram: histogram mức xám tô theo màu từng cụm cho thấy các vật khác màu nhưng cùng độ sáng (đỏ và tím trên ảnh tổng hợp có mức xám 114 và 113; chuối và nền xám trên ảnh giỏ chuối) chồng lên nhau trên histogram, nên phân ngưỡng mức xám không tách được, còn phân cụm trên ba kênh màu thì tách được.
4. So sánh với K-Means trên cùng tập ảnh: 5 thực nghiệm, mỗi ảnh 5 seed; bốn thực nghiệm đầu trên 7 ảnh, thực nghiệm 5 chạy hàng loạt trên 60 ảnh (30 ảnh thật, 30 ảnh tổng hợp có nhãn). Kết quả chính:
   - Ở cùng số cụm, hai thuật toán có chất lượng tương đương trên ảnh tự nhiên (26/30 ảnh PSNR lệch không quá 0,2 dB).
   - Trên ảnh tổng hợp có nhãn, ISODATA tự tìm đúng 5 cụm từ mọi số tâm khởi tạo đã thử (2 đến 16) và đúng 99,8% ở cả 5 seed. K-Means với k đúng vẫn kẹt cực tiểu cục bộ ở 2/5 seed (60,3% và 88,9%), với k sai chỉ còn 83,7% (k = 3) và 55,2% (k = 8).
   - Trên 30 ảnh tổng hợp có 3 đến 7 vùng, ISODATA tìm đúng số vùng ở cả 150 lần chạy (đúng trung bình 99,93%). K-Means được cho đúng số vùng chỉ đạt từ 99% ở 74/150 lần, còn khi dùng chung k = 5 chỉ đạt ở 15/150 lần.
   - Đổi lại, ISODATA chậm hơn trung bình 2,28 lần (1,17 đến 7,31 lần trên 30 ảnh thật) và số cụm phụ thuộc rõ vào ngưỡng tách θS.

Ngoài yêu cầu của đề, nhóm làm thêm chương trình thực nghiệm chạy lại được bằng một lệnh, kết quả lặp lại được nhờ cố định seed, và một trang web demo để chạy thử với ảnh bất kỳ và chỉnh tham số trực tiếp khi vấn đáp.

Qua đề tài, nhóm hiểu rõ hơn rằng ISODATA không "tốt hơn" K-Means một cách tuyệt đối. ISODATA có ích khi chưa biết ảnh có bao nhiêu vùng màu, hoặc khi cần tránh khởi tạo xấu. Khi đã biết số vùng, K-Means đơn giản và nhanh hơn.

## Hạn chế

- Đặc trưng của điểm ảnh chỉ gồm ba giá trị màu, không có vị trí, nên các vùng cùng màu nhưng ở xa nhau vẫn bị gom chung một cụm, và ảnh phân cụm có thể lốm đốm ở vùng nhiễu.
- Khoảng cách Euclid trong không gian RGB chưa sát với cảm nhận màu của mắt người.
- ISODATA có 6 tham số. Trên ảnh tự nhiên, số cụm phụ thuộc vào θS và vào số tâm khởi tạo khi số này lớn (từ 8 trở lên).
- Chỉ ảnh tổng hợp có nhãn chuẩn, nên độ chính xác chưa được đo trên ảnh thật; 30 ảnh thật mới được đánh giá bằng PSNR, Davies–Bouldin và Silhouette.

## Hướng phát triển

- Thêm toạ độ (x, y) vào vector đặc trưng để các điểm ảnh gần nhau dễ vào cùng cụm, cho vùng liền mạch hơn.
- Chuyển sang không gian màu CIELAB, nơi khoảng cách Euclid gần với cảm nhận màu hơn; khi đó θS và θC cũng dễ diễn giải hơn.
- Tự chọn θS từ mức nhiễu của ảnh: TN3 cho thấy θS nên lớn hơn độ lệch chuẩn của nhiễu trong một vùng, nên có thể ước lượng nhiễu trước rồi đặt θS theo đó.
- Tăng tốc: khởi tạo bằng k-means++ [16], lưu điểm ảnh trong cây kd như cách cài đặt ISODATA nhanh của Memarsadeghi và cộng sự [17], hoặc chạy trên ảnh kích thước gốc bằng cách lấy mẫu điểm ảnh.
- Dùng nhãn phân vùng do người vẽ của BSDS500 [18] để đo độ chính xác trên ảnh thật (TN5 mới dùng ảnh của bộ này, chưa dùng nhãn), và so sánh thêm với các phương pháp phân vùng khác như Mean Shift.
