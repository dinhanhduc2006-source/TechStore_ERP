
import csv
from pathlib import Path

# 1. Cau hinh duong dan
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "legacy" / "products.csv"

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 2. Danh sach 20 san pham gia lap
# Cau truc: SKU, Ten, Gia ban, Gia von

products = [
    ("SP001", "Laptop Dell Inspiron 15", 15000000, 12500000),
    ("SP002", "Laptop Asus Vivobook 14", 14000000, 11500000),
    ("SP003", "Laptop HP Pavilion 15", 17000000, 14500000),
    ("SP004", "Laptop Lenovo IdeaPad 3", 13000000, 11000000),
    ("SP005", "iPhone 15 128GB", 18000000, 15500000),
    ("SP006", "Samsung Galaxy A55", 9000000, 7500000),
    ("SP007", "Xiaomi Redmi Note 13", 5000000, 4200000),
    ("SP008", "iPad Gen 10", 10000000, 8500000),
    ("SP009", "Samsung Galaxy Tab A9", 4500000, 3700000),
    ("SP010", "Man hinh Dell 24 inch", 3500000, 2800000),
    ("SP011", "Chuot Logitech G102", 450000, 320000),
    ("SP012", "Ban phim Logitech K380", 650000, 480000),
    ("SP013", "Tai nghe Sony WH-CH520", 1200000, 950000),
    ("SP014", "Tai nghe Apple AirPods 2", 2900000, 2400000),
    ("SP015", "SSD Kingston 500GB", 950000, 750000),
    ("SP016", "SSD Samsung 1TB", 2200000, 1800000),
    ("SP017", "USB SanDisk 64GB", 180000, 120000),
    ("SP018", "Sac du phong Anker 10000mAh", 750000, 550000),
    ("SP019", "Webcam Logitech C270", 600000, 450000),
    ("SP020", "Loa Bluetooth JBL Go 3", 950000, 720000)
]

# 3. Kiem tra ma SKU khong trung lap
sku_list = [product[0] for product in products]

if len(sku_list) != len(set(sku_list)):
    raise ValueError("Duplicate product SKU detected!")

# 4. Tao file CSV tuong thich voi Odoo
with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8-sig",
    newline=""
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "id",
            "name",
            "default_code",
            "list_price",
            "standard_price",
            "type",
            "is_storable"
        ]
    )

    writer.writeheader()

    for sku, name, price, cost in products:

        writer.writerow({
            "id": f"legacy_{sku}",
            "name": name,
            "default_code": sku,
            "list_price": price,
            "standard_price": cost,
            "type": "Goods",
            "is_storable": "True"
        })

# 5. Hien thi ket qua
print("=" * 55)
print("TECHSTORE - PRODUCT DATA GENERATOR")
print("=" * 55)
print(f"Total products : {len(products)}")
print(f"Unique SKUs    : {len(set(sku_list))}")
print("Duplicate SKUs : 0")
print("Currency       : VND")
print(f"Output file    : {OUTPUT_FILE}")
print("=" * 55)
print("PRODUCT DATA GENERATION COMPLETED!")
