
import csv
import logging
import time
from pathlib import Path

# Tai su dung ham kiem tra tu file cu
from prepare_data import is_valid_email, is_valid_phone


# 1. Cau hinh duong dan
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "legacy" / "customers_update.csv"
CLEAN_FILE = BASE_DIR / "output" / "customers_update_clean.csv"
REJECTED_FILE = BASE_DIR / "output" / "rejected_update.csv"
LOG_FILE = BASE_DIR / "logs" / "integration_update.log"

# Tao thu muc neu chua ton tai
CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)


# 2. Cau hinh ghi log rieng
logger = logging.getLogger("customer_update")
logger.setLevel(logging.INFO)
logger.propagate = False

handler = logging.FileHandler(
    LOG_FILE,
    encoding="utf-8"
)

handler.setFormatter(
    logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )
)

logger.addHandler(handler)


# 3. Ham xu ly du lieu cap nhat
def update_customer():

    start_time = time.perf_counter()

    valid_customers = []
    rejected_customers = []
    seen_ids = set()
    total = 0

    logger.info("START - TechStore incremental update")

    # Kiem tra file dau vao
    if not INPUT_FILE.exists():
        logger.error("Input file not found: %s", INPUT_FILE)
        print(f"ERROR: Input file not found: {INPUT_FILE}")
        return

    # 4. Doc du lieu Legacy
    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required_fields = {
            "customer_id",
            "full_name",
            "email",
            "phone"
        }

        if not required_fields.issubset(reader.fieldnames or []):
            logger.error("Invalid CSV headers")
            print("ERROR: Invalid CSV headers")
            return

        for row in reader:

            total += 1

            # Chuan hoa du lieu
            customer_id = (row["customer_id"] or "").strip().upper()
            name = " ".join((row["full_name"] or "").split())
            email = (row["email"] or "").strip().lower()
            phone = (row["phone"] or "").strip()

            errors = []

            # 5. Kiem tra tinh hop le
            if not customer_id:
                errors.append("Missing customer ID")

            elif customer_id in seen_ids:
                errors.append("Duplicate customer ID")

            if not name:
                errors.append("Missing customer name")

            if not is_valid_email(email):
                errors.append("Invalid email format")

            if not is_valid_phone(phone):
                errors.append("Invalid phone format")

            # 6. Xu ly ban ghi loi
            if errors:

                reason = "; ".join(errors)

                rejected_customers.append({
                    "customer_id": customer_id,
                    "full_name": name,
                    "email": email,
                    "phone": phone,
                    "error_reason": reason
                })

                logger.warning(
                    "Rejected %s: %s",
                    customer_id,
                    reason
                )

                continue

            seen_ids.add(customer_id)

            # 7. Anh xa sang cau truc Odoo
            external_id = f"legacy_{customer_id}"

            valid_customers.append({
                "id": external_id,
                "name": name,
                "email": email,
                "phone": phone
            })

            logger.info(
                "Prepared update: %s | Name: %s | Phone: %s",
                external_id,
                name,
                phone
            )

    # 8. Ghi file cap nhat hop le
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

    # 9. Ghi file du lieu loi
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

    # 10. Thong ke ket qua
    valid_count = len(valid_customers)
    rejected_count = len(rejected_customers)

    duration = time.perf_counter() - start_time

    success_rate = (
        valid_count / total * 100 if total else 0
    )

    logger.info("Total records: %s", total)
    logger.info("Valid records: %s", valid_count)
    logger.info("Rejected records: %s", rejected_count)
    logger.info("Processing time: %.4f seconds", duration)
    logger.info("END - Incremental update preparation")

    # 11. Hien thi ket qua
    print("=" * 60)
    print("TECHSTORE - INCREMENTAL UPDATE ADAPTER")
    print("=" * 60)

    print(f"Total records     : {total}")
    print(f"Valid records     : {valid_count}")
    print(f"Rejected records  : {rejected_count}")
    print(f"Valid rate        : {success_rate:.2f}%")
    print(f"Processing time   : {duration:.4f} seconds")

    print("-" * 60)

    print(f"Clean file    : {CLEAN_FILE}")
    print(f"Rejected file : {REJECTED_FILE}")
    print(f"Log file      : {LOG_FILE}")

    print("=" * 60)
    print("UPDATE DATA PREPARATION COMPLETED!")


if __name__ == "__main__":
    update_customer()
