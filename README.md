# Hướng dẫn Khởi chạy Website với XAMPP (MySQL)

Dự án này là trang **Website bán Giày** (sử dụng framework Python Django). Đặc biệt, hệ thống đã được tinh chỉnh để có thể chạy trực tiếp với phần mềm **XAMPP (MySQL)** một cách cực kỳ đơn giản.

Để có thể khởi chạy và làm việc với dự án này trên máy của bạn, vui lòng làm theo hướng dẫn từng bước dưới đây.

---

## 1. Yêu cầu Cài đặt
1. Cài đặt phần mềm **XAMPP** (để chạy MySQL Server).
2. Cài đặt ngôn ngữ **Python** trên Windows (khuyên dùng Python 3.9+). 
   - *Lưu ý: Khi cài đặt Python, nhớ đánh dấu vào ô `Add Python to PATH`.*

---

## 2. Thiết lập Cơ Sở Dữ Liệu (Database)

Vì dự án chạy trên MySQL, trước khi bật web, ta cần phải tạo một Cơ sở dữ liệu và nạp dữ liệu cũ vào.

### Bước 2.1: Bật máy chủ MySQL
- Mở **XAMPP Control Panel**.
- Bấm **Start** ở cả 2 mục là **Apache** và **MySQL**.

### Bước 2.2: Tạo CSDL trên phpMyAdmin
- Mở trình duyệt web và truy cập vào địa chỉ: [http://localhost/phpmyadmin](http://localhost/phpmyadmin)
- Nhấp vào mục (tab) **SQL** trên thanh điều hướng.
- Mở thư mục chứa dự án này, tìm đến tệp có tên `init_database.sql`.
- Copy toàn bộ nội dung trong tệp đó, dán vào ô nhập lệnh của phpMyAdmin và nhấn **Go** (Thực hiện).
*(Lệnh này sẽ tạo ra một database trống mang tên `sportx_db`)*.

---

## 3. Cài đặt Môi trường Dự án

Tiếp theo, ta cần mở Terminal (CMD hoặc PowerShell) để cài đặt các thư viện cần thiết.

- Mở thư mục **`backend`** của dự án.
- Chuột phải tại vùng trống, chọn **"Open in Terminal"** (hoặc mở cmd và `cd` vào thư mục `backend`).

*(Tùy chọn nhưng khuyên dùng: Tạo và kích hoạt môi trường ảo)*
```bash
python -m venv venv
venv\Scripts\activate
```

**Cài đặt thư viện:**
Trong cửa sổ Terminal, chạy câu lệnh sau:
```bash
pip install -r requirements\base.txt
```
*(Lưu ý: Hệ thống đã được tích hợp thư viện thuần `PyMySQL` nên sẽ không lo gặp lỗi thiếu trình biên dịch C++ trên Windows).*

---

## 4. Tạo Cấu trúc bảng & Nạp Dữ liệu

Vẫn ở cửa sổ Terminal (trong thư mục `backend`):

### Bước 4.1: Tạo bảng
Lệnh này sẽ báo cho hệ thống tự động điền các bảng vào bên trong CSDL `sportx_db` vừa tạo:
```bash
python manage.py migrate
```

### Bước 4.2: Nạp dữ liệu cũ (Tài khoản, Sản phẩm, ...)
Cơ sở dữ liệu lúc này còn trống không. Để trang web có sản phẩm, ta sẽ nạp toàn bộ file backup dữ liệu (đã được lưu ở file `data_export.json`).

Nếu bạn dùng **PowerShell**:
```powershell
$env:PYTHONUTF8="1"
python manage.py loaddata ..\data_export.json
```

Nếu bạn dùng **CMD**:
```cmd
set PYTHONUTF8=1
python manage.py loaddata ..\data_export.json
```

---

## 5. Khởi chạy Server!

Vậy là xong! Mọi cấu hình đã hoàn tất.
Để chạy trang web, bạn hãy nhập lệnh:
```bash
python manage.py runserver
```

Khi dòng lệnh chạy thành công, hãy mở trình duyệt lên và vào địa chỉ:
👉 **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)**

Chúc bạn thành công!
