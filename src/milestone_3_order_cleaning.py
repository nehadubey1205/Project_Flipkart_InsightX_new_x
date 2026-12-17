## Milestone 3 · Prepare reliable order records
# **From the team:** Operations has noticed repeated IDs, inconsistent order labels, and delivery-date issues. Without cleaning, the team may miscount orders or report misleading delays.

# **Your responsibility:** Produce a clean order-level source. Keep one record per order ID, normalize order statuses, ensure order amounts are numeric, and make order and delivery dates usable for comparisons. Treat non-delivered orders with no actual delivery date differently from invalid/missing dates on delivered orders. Explain your handling of ambiguous values.

# **Handover evidence:** Create **`orders_clean`**, preserving key source fields: `order_id`, `customer_id`, `customer_city`, `order_date`, `promised_delivery_date`, `actual_delivery_date`, `product_category`, `order_amount`, `order_status`. Include a concise cleaning note.

# ============================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 3: PREPARE RELIABLE ORDER RECORDS
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. LOAD RAW ORDERS DATA
# ------------------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"
REFUNDS_FILE = DATA_DIR / "refunds.xlsx"

ORDERS_FILE = DATA_DIR / "orders.csv"

orders_df = pd.read_csv(ORDERS_FILE)

print("=" * 65)
print("MILESTONE 3: ORDER DATA CLEANING")
print("=" * 65)

print("\nRaw dataset shape:", orders_df.shape)


# ------------------------------------------------------------
# 2. VALIDATE REQUIRED COLUMNS
# ------------------------------------------------------------

required_columns = [
    "order_id",
    "customer_id",
    "customer_city",
    "order_date",
    "promised_delivery_date",
    "actual_delivery_date",
    "product_category",
    "order_amount",
    "order_status"
]

missing_columns = [
    col for col in required_columns
    if col not in orders_df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )


# ------------------------------------------------------------
# 3. CREATE WORKING COPY
# ------------------------------------------------------------

orders_work = orders_df.copy()

# Preserve identifiers as strings
orders_work["order_id"] = (
    orders_work["order_id"]
    .astype("string")
    .str.strip()
)

# Remove rows without an identifiable order ID
missing_order_id_count = orders_work["order_id"].isna().sum()

orders_work = orders_work.dropna(subset=["order_id"])


# ------------------------------------------------------------
# 4. CHECK DUPLICATE ORDER IDs
# ------------------------------------------------------------

duplicate_mask = orders_work.duplicated(
    subset=["order_id"],
    keep=False
)

duplicate_records = orders_work[duplicate_mask].copy()

duplicate_order_count = (
    duplicate_records["order_id"].nunique()
)

duplicate_row_count = len(duplicate_records)

print("\nDUPLICATE ORDER REVIEW")
print("-" * 65)

print("Duplicate order IDs:", duplicate_order_count)
print("Rows involved in duplicates:", duplicate_row_count)

# Identify conflicting duplicate records
conflicting_duplicate_ids = []

for order_id, group in duplicate_records.groupby("order_id"):
    if group[required_columns].nunique(dropna=False).gt(1).any():
        conflicting_duplicate_ids.append(order_id)

print(
    "Order IDs with conflicting records:",
    len(conflicting_duplicate_ids)
)

# Keep first occurrence in original source order
orders_work = orders_work.drop_duplicates(
    subset=["order_id"],
    keep="first"
)


# ------------------------------------------------------------
# 5. STANDARDIZE ORDER STATUS
# ------------------------------------------------------------

orders_work["order_status"] = (
    orders_work["order_status"]
    .astype("string")
    .str.strip()
    .str.casefold()
)

status_mapping = {
    "delivered": "Delivered",
    "pending": "Pending",
    "cancelled": "Cancelled",
    "canceled": "Cancelled",
    "shipped": "Shipped",
    "in transit": "In Transit",
    "processing": "Processing"
}

orders_work["order_status"] = (
    orders_work["order_status"]
    .map(status_mapping)
    .fillna(
        orders_work["order_status"].str.title()
    )
)

print("\nSTANDARDIZED ORDER STATUSES")
print("-" * 65)

print(
    orders_work["order_status"]
    .value_counts(dropna=False)
)


# ------------------------------------------------------------
# 6. CONVERT ORDER AMOUNT TO NUMERIC
# ------------------------------------------------------------

amount_values = (
    orders_work["order_amount"]
    .astype("string")
    .str.replace(",", "", regex=False)
    .str.replace("₹", "", regex=False)
    .str.replace(r"(?i)^rs\.?\s*", "", regex=True)
    .str.strip()
)

orders_work["order_amount"] = pd.to_numeric(
    amount_values,
    errors="coerce"
)

invalid_amount_count = orders_work["order_amount"].isna().sum()

print("\nORDER AMOUNT REVIEW")
print("-" * 65)

print("Missing or invalid order amounts:", invalid_amount_count)


# ------------------------------------------------------------
# 7. CONVERT DATE COLUMNS TO DATETIME
# ------------------------------------------------------------

date_columns = [
    "order_date",
    "promised_delivery_date",
    "actual_delivery_date"
]

for col in date_columns:
    orders_work[col] = pd.to_datetime(
        orders_work[col],
        errors="coerce"
    )

print("\nDATE CONVERSION COMPLETED")


# ------------------------------------------------------------
# 8. IDENTIFY DELIVERY DATE ISSUES
# ------------------------------------------------------------

delivered_mask = (
    orders_work["order_status"] == "Delivered"
)

# Delivered orders without an actual delivery date
delivered_missing_actual = (
    delivered_mask
    & orders_work["actual_delivery_date"].isna()
)

# Non-delivered orders without an actual delivery date
non_delivered_missing_actual = (
    ~delivered_mask
    & orders_work["actual_delivery_date"].isna()
)

# Dates that are earlier than the order date
actual_before_order = (
    orders_work["actual_delivery_date"].notna()
    & orders_work["order_date"].notna()
    & (
        orders_work["actual_delivery_date"]
        < orders_work["order_date"]
    )
)

promised_before_order = (
    orders_work["promised_delivery_date"].notna()
    & orders_work["order_date"].notna()
    & (
        orders_work["promised_delivery_date"]
        < orders_work["order_date"]
    )
)

print("\nDELIVERY DATE QUALITY REVIEW")
print("-" * 65)

print(
    "Delivered orders missing actual date:",
    delivered_missing_actual.sum()
)

print(
    "Non-delivered orders missing actual date:",
    non_delivered_missing_actual.sum()
)

print(
    "Actual delivery before order date:",
    actual_before_order.sum()
)

print(
    "Promised delivery before order date:",
    promised_before_order.sum()
)


# ------------------------------------------------------------
# 9. CREATE CLEAN ORDER DATAFRAME
# ------------------------------------------------------------

orders_clean = orders_work[required_columns].copy()

# Reset index
orders_clean = orders_clean.reset_index(drop=True)


# ------------------------------------------------------------
# 10. FINAL CLEAN DATASET REVIEW
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("FINAL CLEAN ORDERS DATASET")
print("=" * 65)

print("\nClean dataset sample:")
print(orders_clean.head(5).to_string(index=False))

print("\nClean dataset shape:", orders_clean.shape)

print("\nClean dataset information:")
orders_clean.info()

print("\nMissing values in clean dataset:")
print(orders_clean.isnull().sum())


# ------------------------------------------------------------
# 11. CLEANING SUMMARY
# ------------------------------------------------------------

cleaning_summary = pd.DataFrame({
    "Metric": [
        "Raw records",
        "Records with missing order IDs",
        "Distinct duplicate order IDs",
        "Rows involved in duplicate IDs",
        "Conflicting duplicate order IDs",
        "Final clean order records",
        "Invalid or missing order amounts",
        "Delivered orders missing actual dates",
        "Non-delivered orders missing actual dates",
        "Actual dates before order dates",
        "Promised dates before order dates"
    ],

    "Count": [
        len(orders_df),
        missing_order_id_count,
        duplicate_order_count,
        duplicate_row_count,
        len(conflicting_duplicate_ids),
        len(orders_clean),
        invalid_amount_count,
        delivered_missing_actual.sum(),
        non_delivered_missing_actual.sum(),
        actual_before_order.sum(),
        promised_before_order.sum()
    ]
})

print("\n" + "=" * 65)
print("ORDER CLEANING SUMMARY")
print("=" * 65)

print(cleaning_summary.to_string(index=False))


# ------------------------------------------------------------
# 12. CLEANING NOTE
# ------------------------------------------------------------

cleaning_note = """
1. Original orders_df was preserved without modification.
2. Rows with missing order IDs were excluded.
3. Duplicate order IDs were reduced to one record,
   retaining the first source occurrence.
4. Conflicting duplicate IDs were identified for review.
5. Order statuses were standardized.
6. Order amounts were converted to numeric values.
7. Date columns were converted to datetime.
8. Invalid dates were converted to NaT.
9. Non-delivered orders with missing actual delivery dates
   were retained as expected missing values.
10. Delivered orders with missing actual delivery dates
    were retained and flagged for investigation.
11. No missing values were artificially filled.
"""

print("\nCLEANING NOTE")
print("-" * 65)
print(cleaning_note)

print("\nMILESTONE 3 COMPLETED")
# Export cleaned orders dataset

OUTPUT_FILE = DATA_DIR / "orders_clean.csv"

orders_clean.to_csv(OUTPUT_FILE, index=False)

print(f"\nClean dataset saved to: {OUTPUT_FILE}")