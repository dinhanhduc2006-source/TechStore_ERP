
import csv
from pathlib import Path

# Duong dan file du lieu Legacy
output_file = Path(__file__).resolve().parent / "customers_raw.csv"

# Danh sach ho va ten gia lap
last_names = [
    "Nguyễn", "Trần", "Lê", "Phạm", "Hoàng",
    "Phan", "Vũ", "Đặng", "Bùi", "Đỗ"
]

first_names = [
    "Văn An", "Thị Bình", "Minh Châu",
    "Quang Dũng", "Thu Hà"
]

customers = []

# Tao 50 khach hang hop le
for i in range(1, 51):
    last_name = last_names[(i - 1) // 5]
    first_name = first_names[(i - 1) % 5]

    customers.append({
        "customer_id": f"KH{i:03d}",
        "full_name": f"{last_name} {first_name}",
        "email": f"customer{i:03d}@example.com",
        "phone": f"090000{i:04d}"
    })

# Loi 1: Trung ma khach hang
customers.append({
    "customer_id": "KH001",
    "full_name": "Khách hàng trùng mã",
    "email": "duplicate@example.com",
    "phone": "0900000051"
})

# Loi 2: Thieu ten khach hang
customers.append({
    "customer_id": "KH051",
    "full_name": "",
    "email": "missingname@example.com",
    "phone": "0900000052"
})

# Loi 3: Email sai dinh dang
customers.append({
    "customer_id": "KH052",
    "full_name": "Khách hàng lỗi email",
    "email": "invalid-email",
    "phone": "0900000053"
})

# Ghi du lieu vao file CSV
with open(
    output_file,
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "customer_id",
            "full_name",
            "email",
            "phone"
        ]
    )

    writer.writeheader()
    writer.writerows(customers)

print("=" * 50)
print("TECHSTORE - LEGACY DATA GENERATOR")
print("=" * 50)
print(f"Total records: {len(customers)}")
print("Expected valid records: 50")
print("Intentional error records: 3")
print(f"Output file: {output_file}")
print("Data generation completed!")
