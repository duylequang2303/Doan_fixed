# 📝 KỊCH BẢN KIỂM THỬ ỨNG DỤNG (TEST CASES)

Tài liệu này cung cấp các kịch bản kiểm thử chi tiết để người dùng hoặc người kiểm thử có thể kiểm tra toàn bộ các tính năng của hệ thống Phân khúc khách hàng từ đầu đến cuối bằng ngôn ngữ đời thường, dễ hiểu.

---

## 📂 Kịch bản 1: Tải và Kiểm tra dữ liệu (Bước 1)
* **Mục đích**: Đảm bảo hệ thống đọc đúng file dữ liệu và cung cấp thông tin tổng quan dễ hiểu.
* **Các bước thực hiện**:
  1. Mở ứng dụng, tại Sidebar bên trái, nhấp chọn **`1. Tải dữ liệu`**.
  2. Bấm vào nút **`Browse files`** (hoặc kéo thả) để tải file dữ liệu lên (Chọn file `Simple RFM Customer Segmentation - K Means Practice.csv` hoặc `danh_sach_1000_khach_hang_RFM.csv` trong thư mục `data`).
* **Kết quả cần đạt**:
  * Hiện thông báo màu xanh: **`✅ Tuyệt vời! Dữ liệu đầy đủ, không có giá trị thiếu.`** (hoặc cảnh báo màu vàng nếu file có ô trống).
  * Hiện 4 thẻ chỉ số lớn (Tổng số khách hàng, Độ tuổi trung bình, Số ngày chưa mua hàng trung bình, Chi tiêu trung bình) hiển thị đúng số liệu thực tế của file dữ liệu.
  * Mở mục **`📈 Xem chi tiết hành vi mua sắm...`**: các tiêu đề cột phải được dịch sang tiếng Việt (Tuổi khách hàng, Số ngày chưa mua lại, Số lần mua hàng, Số tiền đã chi tiêu).
  * Ô **`2. Tiền xử lý dữ liệu`** ở Sidebar được mở khóa (mất biểu tượng ổ khóa `🔒`).

---

## ⚙️ Kịch bản 2: Tiền xử lý và Chuẩn hóa dữ liệu (Bước 2)
* **Mục đích**: Loại bỏ nhiễu (Outliers), cân bằng thang đo giữa các cột và ghi nhớ lựa chọn của người dùng.
* **Các bước thực hiện**:
  1. Chọn **`2. Tiền xử lý dữ liệu`** ở Sidebar.
  2. Tại ô **`Chọn các cột muốn dùng để phân nhóm`**: Hãy thử click dấu `x` để bỏ cột **Tuổi khách hàng** ra (chỉ giữ lại 3 cột RFM).
  3. Bấm nút xanh **`🚀 Bắt đầu tiền xử lý dữ liệu`**.
  4. Chuyển sang bước khác rồi quay lại bước 2 để kiểm tra xem hệ thống có ghi nhớ các cột đã chọn không.
* **Kết quả cần đạt**:
  * Hiện thông báo: **`✅ Tiền xử lý hoàn tất!`** kèm 3 thẻ báo cáo (số lượng giá trị bất thường bị điều chỉnh, số cột được Log, số cột chuẩn hóa).
  * Click xem tab **`📋 Trước xử lý`** và **`✅ Sau xử lý`**: Thấy dữ liệu sau xử lý đã được đưa về quanh mức `-3 đến +3` (đã có giá trị âm để thuật toán học công bằng).
  * Đọc phần **`💡 Thắc mắc: Tại sao sau khi chuẩn hóa lại có giá trị âm?`**: Đảm bảo nội dung giải thích rõ ràng, dễ hiểu.
  * Xuất hiện các biểu đồ histogram đỏ/xanh overlay tương tác được khi di chuột vào và được dịch nghĩa trục X/Y rõ ràng.
  * Khi quay lại bước 2, cột **Tuổi khách hàng** vẫn nằm ngoài danh sách lựa chọn (hệ thống ghi nhớ bộ nhớ tạm thành công).
  * Ô **`3. Phân cụm khách hàng`** ở Sidebar được mở khóa.

---

## 🧠 Kịch bản 3: Chạy thuật toán Phân cụm (Bước 3)
* **Mục đích**: Chia khách hàng thành các nhóm và tự động đọc vị ý nghĩa từng nhóm mà không bị trùng lặp tên nhãn.
* **Các bước thực hiện**:
  1. Chọn **`3. Phân cụm khách hàng`** ở Sidebar.
  2. Chọn thuật toán **`K-Means`** (hoặc K-Medoids).
  3. Kéo thanh slider số nhóm muốn chia về **`6`** (theo gợi ý tối ưu của đồ thị Elbow).
  4. Bấm nút **`Chạy phân cụm`**.
* **Kết quả cần đạt**:
  * Giao diện hiện vòng xoay tải dữ liệu (spinner) kèm chữ **`Đang chạy phân cụm...`**.
  * Bảng **`Chân dung trung bình của từng nhóm`** hiện ra: các cột được việt hóa và hiển thị trị số trung bình của từng nhóm rõ ràng.
  * Phần **`Ý nghĩa và gợi ý hành động`**: Hiện đúng 6 thẻ nhận xét tương ứng với 6 cụm. **Đặc biệt: Không có cụm nào bị trùng tên nhau** (các cụm có tính chất giống nhau sẽ được tự động ký hiệu thêm *Nhóm A, Nhóm B* để phân biệt).
  * Màu sắc các thẻ hiển thị đúng tính chất (VIP màu vàng Gold, Níu kéo/Ngủ đông màu đỏ cam, v.v.).
  * Ô **`4. Đánh giá chất lượng`** và **`5. Xuất kết quả`** được mở khóa.

---

## 📊 Kịch bản 4: Đánh giá chất lượng phân cụm (Bước 4)
* **Mục đích**: Kiểm tra xem số lượng nhóm bạn vừa chia có thực sự tốt bằng biểu đồ và toán học trực quan.
* **Các bước thực hiện**:
  1. Chọn **`4. Đánh giá chất lượng`** ở Sidebar.
  2. Xem điểm số 3 chỉ số chất lượng trên cùng (Silhouette, Davies-Bouldin, Calinski-Harabasz).
  3. Bấm vào tab **`🔵 Bản đồ phân tán 2D`** và chọn các trục X, Y khác nhau để xem độ tách biệt của các đám mây chấm màu.
  4. Bấm vào tab **`🌐 Không gian 3D`**, nhấn giữ chuột trái kéo xoay biểu đồ 3D để xem các cụm màu có phân tách rõ ràng trong không gian 3 chiều không.
  5. Bấm vào tab **`📉 Elbow`** và bấm **`🚀 Bắt đầu tìm số nhóm tối ưu`** để xem đồ thị "khuỷu tay" vẽ ra có đúng bẻ cong tại mốc 6 không.
* **Kết quả cần đạt**:
  * Trạng thái chất lượng hiển thị rõ ràng bằng tiếng Việt ở cột **Trạng thái hiện tại** của bảng chỉ số (ví dụ: *Tốt, Chấp nhận được, Kém...*).
  * Nút **`🧮 Tìm hiểu cách hệ thống tính ra 3 chỉ số này`** khi bấm vào giải thích theo ví dụ đời thường dễ hiểu.
  * Biểu đồ 3D xoay mượt mà bằng chuột, không bị giật lag.
  * Đọc các phần **`Đọc biểu đồ này như thế nào?`** bên dưới để hiểu ý nghĩa biểu đồ hiển thị.

---

## 📥 Kịch bản 5: Xuất báo cáo kết quả (Bước 5)
* **Mục đích**: Tải dữ liệu đã phân cụm về máy dưới dạng Excel đã được trang trí đẹp mắt.
* **Các bước thực hiện**:
  1. Chọn **`5. Xuất kết quả báo cáo`** ở Sidebar.
  2. Bấm nút **`📥 Tải về file Excel (.xlsx)`** để tải file về máy.
  3. Mở file Excel vừa tải bằng Microsoft Excel hoặc Google Sheets để kiểm tra định dạng.
* **Kết quả cần đạt**:
  * File Excel mở lên **không bị lỗi `###`** (các cột tự động giãn độ rộng vừa vặn với nội dung).
  * Tiêu đề dòng 1 có màu xanh Navy đậm (`#1F4E79`), chữ trắng nổi bật, căn giữa.
  * Các hàng dữ liệu được **tô màu nền pastel nhẹ nhàng** tương ứng với từng nhóm (VIP tô màu vàng nhạt, Rời bỏ tô màu cam nhạt, Trung thành tô màu xanh lá nhạt).
  * Định dạng tiền tệ ở cột chi tiêu hiển thị đẹp mắt (ví dụ: `15.000.000 đ`).
  * Có đầy đủ 3 sheet ở góc dưới: *Danh sách khách hàng*, *Báo cáo phân tích nhóm* và *Diễn giải ý nghĩa*.

---

## 🔄 Kịch bản 6: Chức năng Reset hệ thống
* **Mục đích**: Làm sạch bộ nhớ để phân tích file mới từ đầu.
* **Các bước thực hiện**:
  1. Nhìn xuống dưới Sidebar bên trái, bấm nút **`🔄 Làm mới toàn bộ (Reset)`**.
* **Kết quả cần đạt**:
  * Ứng dụng tự động tải lại trạng thái ban đầu.
  * Tất cả các bước từ 2 đến 5 đều bị khóa lại (`🔒`).
  * Hệ thống tự động nhảy về màn hình **`1. Tải dữ liệu`** trống để sẵn sàng nhận file mới.
