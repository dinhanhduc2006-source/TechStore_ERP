# TechStore ERP – Chủ đề 15 ERP/COTS

Dự án PoC tích hợp dữ liệu khách hàng từ Legacy CSV vào Odoo Community 18, phục vụ quản lý khách hàng, bán hàng và kho của doanh nghiệp TechStore giả lập.

## 1. Yêu cầu môi trường

- Docker Desktop (Linux containers), Docker Compose v2.
- Python 3, PowerShell và trình duyệt web.
- Cổng 8069 còn trống.

## 2. Cấu trúc thư mục

| Thư mục / File | Nội dung                                    |
| -------------- | ------------------------------------------- |
| `legacy/`      | Dữ liệu CSV và chương trình tạo dữ liệu mẫu |
| `integration/` | Chương trình xử lý và cập nhật khách hàng   |
| `output/`      | CSV đã xử lý và bản ghi lỗi                 |
| `logs/`        | Nhật ký xử lý                               |
| `screenshots/` | Ảnh minh chứng                              |
| `compose.yaml` | Cấu hình Docker                             |

## 3. Khởi động hệ thống

Mở Docker Desktop, chờ Engine hoạt động. Mở PowerShell tại thư mục dự án chứa `compose.yaml`:

```powershell
docker compose up -d
docker compose ps
```

Kiểm tra hai container `techstore_odoo` và `techstore_db` đang chạy. Truy cập http://localhost:8069.

Nếu triển khai lần đầu, tạo database tại http://localhost:8069/web/database/manager, không bật dữ liệu demo, sau đó cài Contacts, Sales và Inventory trong Apps. Cấu hình tiền tệ VND nếu cần. Nếu đã có database, sử dụng lại database đó.

## 4. Tích hợp khách hàng

Chạy tại thư mục dự án:

```powershell
python .\integration\prepare_data.py
Get-Content .\output\rejected.csv -Encoding UTF8
```

Kết quả kỳ vọng: 53 bản ghi, 50 hợp lệ và 3 lỗi (trùng mã, thiếu tên, sai email).

Vào Contacts > Import records, chọn `output/customers_clean.csv`. Ánh xạ `id` → External ID, `name` → Name, `email` → Email, `phone` → Phone. Bấm Test rồi Import.

Kiểm tra 50 khách hàng Legacy, import lại và xác nhận tổng số Contacts không tăng. Đối chiếu KH001–KH005, tên tiếng Việt và số 0 đầu số điện thoại. Tổng Contacts có thể bao gồm bản ghi có sẵn.

## 5. Import sản phẩm và demo bán hàng

Vào Inventory > Products > Products > Import records, chọn `legacy/products.csv`.

Ánh xạ `id` → External ID, `name` → Name, `default_code` → Internal Reference, `list_price` → Sales Price, `standard_price` → Cost, `type` → Product Type, `is_storable` → Track Inventory. Bấm Test rồi Import, kiểm tra 20 sản phẩm.

1. Chọn SP001 (Laptop Dell Inspiron 15), dùng Update Quantity để đặt tồn kho bằng 10.
2. Vào Sales > Quotations > New, chọn Nguyễn Văn An và 2 sản phẩm SP001.
3. Confirm > Delivery > Validate (số lượng giao thực tế bằng 2).
4. Kiểm tra Delivery = Done, Delivered = 2, tồn kho = 8.

Nếu thiếu CSV nguồn, chạy `python .\legacy\generate_data.py` hoặc `python .\legacy\generate_products.py` tương ứng. Các chương trình tạo dữ liệu có thể ghi đè CSV mẫu.

## 6. Cập nhật khách hàng

Kiểm tra KH001 có số điện thoại 0900000001 (import lại CSV gốc nếu cần đưa dữ liệu giả lập về trạng thái ban đầu).

```powershell
python .\integration\update_customer.py
```

Import `output/customers_update_clean.csv` vào Contacts với ánh xạ như mục 4. Kiểm tra External ID `legacy_KH001` được giữ nguyên, điện thoại đổi thành 0909999999 và số Contacts không tăng.

## 7. Kiểm tra và chạy lại

```powershell
Get-Content .\logs\integration.log -Encoding UTF8
Get-Content .\logs\integration_update.log -Encoding UTF8
docker compose down
docker compose up -d
docker compose ps
```

Kiểm tra log và xác nhận dữ liệu khách hàng, sản phẩm, đơn hàng, tồn kho vẫn còn trong đúng database sau khi tái tạo container.

Kết quả 10 ca kiểm thử TC01–TC10 được lưu tại `tests/test_results.xlsx`. Khi chạy lại, ghi nhận kết quả thực tế. Video demo sẽ bổ sung sau khi quay.

## 8. Dừng hệ thống và xử lý lỗi

Dừng: `docker compose stop`. Khởi động lại: `docker compose up -d`.

- `no configuration file provided`: chuyển đến thư mục chứa `compose.yaml`.
- Lỗi kết nối Docker Engine: mở Docker Desktop, chờ khởi động và kiểm tra `docker info`.
- Không mở được Odoo: kiểm tra `docker compose ps` và `docker compose logs --tail=50 odoo`.
- Import lỗi: kiểm tra ánh xạ trường, External ID và mã hóa UTF-8.

**Lưu ý:** Không chạy `docker compose down -v` vì có thể xóa dữ liệu. Chỉ sử dụng dữ liệu giả lập; không công khai mật khẩu. Hướng dẫn cần được kiểm tra khi triển khai trên máy mới.
