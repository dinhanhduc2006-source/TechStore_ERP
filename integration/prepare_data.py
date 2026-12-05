
import csv
import re
import logging
import time
from pathlib import Path

# 1. Cau hinh duong dan
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "legacy" / "customers_raw.csv"
CLEAN_FILE = BASE_DIR / "output" / "customers_clean.csv"
REJECTED_FILE = BASE_DIR / "output" / "rejected.csv"
LOG_FILE = BASE_DIR / "logs" / "integration.log"

# Tao thu muc neu chua ton tai
CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

# 2. Cau hinh ghi log
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8"
)

# 3. Ham kiem tra email
def is_valid_email(email):
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.fullmatch(pattern, email))


# 4. Ham kiem tra so dien thoai
def is_valid_phone(phone):
    return bool(re.fullmatch(r"0[0-9]{9}", phone))


# 5. Ham xu ly du lieu
def prepare_data():
    start_time = time.perf_counter()

    valid_customers = []
    rejected_customers = []
    seen_ids = set()
    total = 0

    logging.info("START - TechStore data integration")

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            total += 1

            # Chuan hoa du lieu
            customer_id = row["customer_id"].strip().upper()
            name = " ".join(row["full_name"].split())
            email = row["email"].strip().lower()
            phone = row["phone"].strip()

            errors = []

            # Kiem tra ma khach hang
            if not customer_id:
                errors.append("Missing customer ID")
            elif customer_id in seen_ids:
                errors.append("Duplicate customer ID")

            # Kiem tra ten
            if not name:
                errors.append("Missing customer name")

            # Kiem tra email
            if not is_valid_email(email):
                errors.append("Invalid email format")

            # Kiem tra so dien thoai
            if not is_valid_phone(phone):
                errors.append("Invalid phone format")

            # Xu ly ban ghi loi
            if errors:
                reason = "; ".join(errors)

                rejected_customers.append({
                    **row,
                    "error_reason": reason
                })

                logging.warning(
                    "Rejected %s: %s",
                    customer_id,
                    reason
                )

                continue

            # Ghi nhan ma khach hang hop le
            seen_ids.add(customer_id)

            # Anh xa sang cau truc Odoo
            valid_customers.append({
                "id": f"legacy_{customer_id}",
                "name": name,
                "email": email,
                "phone": phone
            })

    # 6. Ghi file du lieu hop le
    with open(
        CLEAN_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["id", "name", "email", "phone"]
        )

        writer.writeheader()
        writer.writerows(valid_customers)

    # 7. Ghi file du lieu loi
    with open(
        REJECTED_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "customer_id",
                "full_name",
                "email",
                "phone",
                "error_reason"
            ]
        )

        writer.writeheader()
        writer.writerows(rejected_customers)

    # 8. Thong ke ket qua
    valid_count = len(valid_customers)
    rejected_count = len(rejected_customers)

    duration = time.perf_counter() - start_time

    success_rate = (
        valid_count / total * 100 if total else 0
    )

    logging.info("Total records: %s", total)
    logging.info("Valid records: %s", valid_count)
    logging.info("Rejected records: %s", rejected_count)
    logging.info("Processing time: %.4f seconds", duration)
    logging.info("END - Data integration preparation")

    # 9. Hien thi ket qua
    print("=" * 55)
    print("TECHSTORE - PYTHON INTEGRATION ADAPTER")
    print("=" * 55)
    print(f"Total records     : {total}")
    print(f"Valid records     : {valid_count}")
    print(f"Rejected records  : {rejected_count}")
    print(f"Valid rate        : {success_rate:.2f}%")
    print(f"Processing time   : {duration:.4f} seconds")
    print("-" * 55)
    print(f"Clean file    : {CLEAN_FILE}")
    print(f"Rejected file : {REJECTED_FILE}")
    print(f"Log file      : {LOG_FILE}")
    print("=" * 55)
    print("DATA PREPARATION COMPLETED!")


if __name__ == "__main__":
    prepare_data()
