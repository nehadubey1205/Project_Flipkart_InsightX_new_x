
# ============================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 8: FINAL ORDER INVESTIGATION VIEW
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. DEFINE FILE PATHS
# ------------------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"

ORDERS_FILE = DATA_DIR / "orders_clean.csv"
REFUNDS_FILE = DATA_DIR / "refunds_by_order.csv"
COMPLAINTS_FILE = DATA_DIR / "complaints_by_order.csv"

RAW_REFUNDS_FILE = DATA_DIR / "refunds_clean.csv"
RAW_COMPLAINTS_FILE = DATA_DIR / "complaints_clean.csv"

OUTPUT_FILE = DATA_DIR / "final_orders_df.csv"


# ------------------------------------------------------------
# 2. CHECK REQUIRED FILES
# ------------------------------------------------------------

required_files = [
    ORDERS_FILE,
    REFUNDS_FILE,
    COMPLAINTS_FILE,
    RAW_REFUNDS_FILE,
    RAW_COMPLAINTS_FILE
]

missing_files = [
    file.name for file in required_files
    if not file.exists()
]

if missing_files:
    raise FileNotFoundError(
        f"Required files are missing: {missing_files}"
    )


# ------------------------------------------------------------
# 3. LOAD ALL DATASETS
# ------------------------------------------------------------

print("=" * 75)
print("MILESTONE 8: FINAL ORDER INTEGRATION")
print("=" * 75)

orders_clean = pd.read_csv(
    ORDERS_FILE,
    dtype={"order_id": "string"}
)

refunds_by_order = pd.read_csv(
    REFUNDS_FILE,
    dtype={"order_id": "string"}
)

complaints_by_order = pd.read_csv(
    COMPLAINTS_FILE,
    dtype={"order_id": "string"}
)

refunds_clean = pd.read_csv(
    RAW_REFUNDS_FILE,
    dtype={"order_id": "string"}
)

complaints_clean = pd.read_csv(
    RAW_COMPLAINTS_FILE,
    dtype={"order_id": "string"}
)

print("\nDATASET SHAPES")

print("Orders:", orders_clean.shape)
print("Refunds by order:", refunds_by_order.shape)
print("Complaints by order:", complaints_by_order.shape)


# ------------------------------------------------------------
# 4. VALIDATE REQUIRED COLUMNS
# ------------------------------------------------------------

required_order_columns = [
    "order_id",
    "customer_id",
    "customer_city",
    "order_status",
    "delivery_delay_days"
]

required_refund_columns = [
    "order_id",
    "refund_count",
    "total_refund_amount",
    "pending_or_failed_refund_count"
]

required_complaint_columns = [
    "order_id",
    "complaint_count",
    "open_complaint_count"
]

for col in required_order_columns:
    if col not in orders_clean.columns:
        raise ValueError(f"Missing order column: {col}")

for col in required_refund_columns:
    if col not in refunds_by_order.columns:
        raise ValueError(f"Missing refund column: {col}")

for col in required_complaint_columns:
    if col not in complaints_by_order.columns:
        raise ValueError(f"Missing complaint column: {col}")


# ------------------------------------------------------------
# 5. STANDARDIZE ORDER IDs
# ------------------------------------------------------------

def standardize_order_id(df):

    df = df.copy()

    df["order_id"] = (
        df["order_id"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    return df


orders_clean = standardize_order_id(orders_clean)

refunds_by_order = standardize_order_id(refunds_by_order)

complaints_by_order = standardize_order_id(complaints_by_order)

refunds_clean = standardize_order_id(refunds_clean)

complaints_clean = standardize_order_id(complaints_clean)


# ------------------------------------------------------------
# 6. VALIDATE ORDER-LEVEL UNIQUENESS
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("1. DATA UNIQUENESS VALIDATION")
print("=" * 75)

if orders_clean["order_id"].isna().any():
    raise ValueError(
        "Orders dataset contains missing order IDs."
    )

if orders_clean["order_id"].duplicated().any():
    raise ValueError(
        "Duplicate order IDs found in orders_clean."
    )

if refunds_by_order["order_id"].isna().any():
    raise ValueError(
        "Refund aggregation contains missing order IDs."
    )

if refunds_by_order["order_id"].duplicated().any():
    raise ValueError(
        "Duplicate order IDs found in refunds_by_order."
    )

if complaints_by_order["order_id"].isna().any():
    raise ValueError(
        "Complaint aggregation contains missing order IDs."
    )

if complaints_by_order["order_id"].duplicated().any():
    raise ValueError(
        "Duplicate order IDs found in complaints_by_order."
    )

print("Orders: one row per order ID.")
print("Refund aggregation: one row per order ID.")
print("Complaint aggregation: one row per order ID.")


# ------------------------------------------------------------
# 7. IDENTIFY UNKNOWN ORDER REFERENCES
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("2. UNKNOWN ORDER REFERENCE INVESTIGATION")
print("=" * 75)

valid_order_ids = set(
    orders_clean["order_id"].dropna()
)

# Refund records referring to orders not present in orders
unknown_refunds = refunds_clean[
    refunds_clean["order_id"].notna()
    & ~refunds_clean["order_id"].isin(valid_order_ids)
].copy()

# Complaint records referring to orders not present in orders
unknown_complaints = complaints_clean[
    complaints_clean["order_id"].notna()
    & ~complaints_clean["order_id"].isin(valid_order_ids)
].copy()

# Records with missing order links
refunds_missing_order_id = refunds_clean[
    refunds_clean["order_id"].isna()
].copy()

complaints_missing_order_id = complaints_clean[
    complaints_clean["order_id"].isna()
].copy()

print(
    "Refund records linked to unknown orders:",
    len(unknown_refunds)
)

print(
    "Distinct unknown refund order IDs:",
    unknown_refunds["order_id"].nunique()
)

print(
    "Complaint records linked to unknown orders:",
    len(unknown_complaints)
)

print(
    "Distinct unknown complaint order IDs:",
    unknown_complaints["order_id"].nunique()
)

print(
    "Refund records with missing order ID:",
    len(refunds_missing_order_id)
)

print(
    "Complaint records with missing order ID:",
    len(complaints_missing_order_id)
)


# ------------------------------------------------------------
# 8. SELECT REQUIRED ORDER COLUMNS
# ------------------------------------------------------------

orders_base = orders_clean[
    [
        "order_id",
        "customer_id",
        "customer_city",
        "order_status",
        "delivery_delay_days"
    ]
].copy()

original_order_count = len(orders_base)

print("\nOriginal order count:", original_order_count)


# ------------------------------------------------------------
# 9. MERGE REFUNDS WITH ORDERS
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("3. INTEGRATING REFUND INFORMATION")
print("=" * 75)

orders_refunds = orders_base.merge(
    refunds_by_order[
        [
            "order_id",
            "refund_count",
            "total_refund_amount",
            "pending_or_failed_refund_count"
        ]
    ],
    on="order_id",
    how="left",
    validate="one_to_one",
    indicator="_refund_merge"
)

print("\nRefund merge results:")

print(
    orders_refunds["_refund_merge"]
    .value_counts()
)

# Fill absent refund counts with zero
refund_count_columns = [
    "refund_count",
    "pending_or_failed_refund_count"
]

orders_refunds[refund_count_columns] = (
    orders_refunds[refund_count_columns]
    .fillna(0)
    .astype("int64")
)

# Zero amount means no refund request.
# Preserve NaN if refund requests exist but all amounts are missing.
no_refund_mask = orders_refunds["refund_count"].eq(0)

orders_refunds.loc[
    no_refund_mask,
    "total_refund_amount"
] = 0


# ------------------------------------------------------------
# 10. MERGE COMPLAINT INFORMATION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("4. INTEGRATING COMPLAINT INFORMATION")
print("=" * 75)

orders_refunds_complaints = orders_refunds.merge(
    complaints_by_order[
        [
            "order_id",
            "complaint_count",
            "open_complaint_count"
        ]
    ],
    on="order_id",
    how="left",
    validate="one_to_one",
    indicator="_complaint_merge"
)

print("\nComplaint merge results:")

print(
    orders_refunds_complaints["_complaint_merge"]
    .value_counts()
)

# Fill missing complaint counts with zero
complaint_count_columns = [
    "complaint_count",
    "open_complaint_count"
]

orders_refunds_complaints[
    complaint_count_columns
] = (
    orders_refunds_complaints[
        complaint_count_columns
    ]
    .fillna(0)
    .astype("int64")
)


# ------------------------------------------------------------
# 11. CREATE FINAL ORDERS DATAFRAME
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("5. FINAL CONSOLIDATED ORDER DATASET")
print("=" * 75)

final_columns = [
    "order_id",
    "customer_id",
    "customer_city",
    "order_status",
    "delivery_delay_days",
    "refund_count",
    "total_refund_amount",
    "pending_or_failed_refund_count",
    "complaint_count",
    "open_complaint_count"
]

final_orders_df = orders_refunds_complaints[
    final_columns
].copy()

print("\nFINAL DATASET SAMPLE")

print(
    final_orders_df.head(10).to_string(index=False)
)

print("\nFinal dataset shape:", final_orders_df.shape)


# ------------------------------------------------------------
# 12. ROW-COUNT RECONCILIATION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("6. ROW-COUNT RECONCILIATION")
print("=" * 75)

row_reconciliation = pd.DataFrame({

    "Stage": [
        "Original cleaned orders",
        "After refund integration",
        "After complaint integration",
        "Final consolidated orders"
    ],

    "Row_Count": [
        len(orders_clean),
        len(orders_refunds),
        len(orders_refunds_complaints),
        len(final_orders_df)
    ]
})

row_reconciliation["Difference_From_Original"] = (
    row_reconciliation["Row_Count"]
    - original_order_count
)

print(row_reconciliation.to_string(index=False))


# ------------------------------------------------------------
# 13. FINAL DATA QUALITY CHECKS
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("7. FINAL DATA QUALITY VALIDATION")
print("=" * 75)

print(
    "Unique order IDs:",
    final_orders_df["order_id"].nunique()
)

print(
    "Duplicate order IDs:",
    final_orders_df["order_id"].duplicated().sum()
)

print(
    "Missing order IDs:",
    final_orders_df["order_id"].isna().sum()
)

print(
    "Orders with no refund requests:",
    final_orders_df["refund_count"].eq(0).sum()
)

print(
    "Orders with no complaints:",
    final_orders_df["complaint_count"].eq(0).sum()
)

print(
    "Orders with pending/failed refunds:",
    final_orders_df[
        "pending_or_failed_refund_count"
    ].gt(0).sum()
)

print(
    "Orders with open complaints:",
    final_orders_df[
        "open_complaint_count"
    ].gt(0).sum()
)

# Critical reconciliation checks
assert len(final_orders_df) == original_order_count

assert final_orders_df["order_id"].is_unique

assert final_orders_df["order_id"].notna().all()

assert final_orders_df["refund_count"].notna().all()

assert final_orders_df["complaint_count"].notna().all()

assert (
    final_orders_df["pending_or_failed_refund_count"]
    .notna().all()
)

assert (
    final_orders_df["open_complaint_count"]
    .notna().all()
)

print("\nAll final integration checks passed!")


# ------------------------------------------------------------
# 14. SAVE FINAL OUTPUTS
# ------------------------------------------------------------

final_orders_df.to_csv(
    OUTPUT_FILE,
    index=False
)

row_reconciliation.to_csv(
    DATA_DIR / "milestone_8_row_reconciliation.csv",
    index=False
)

unknown_refunds.to_csv(
    DATA_DIR / "unknown_order_refunds.csv",
    index=False
)

unknown_complaints.to_csv(
    DATA_DIR / "unknown_order_complaints.csv",
    index=False
)

print("\n" + "=" * 75)
print("MILESTONE 8 COMPLETED SUCCESSFULLY")
print("=" * 75)

print("Created: final_orders_df.csv")
print("Created: milestone_8_row_reconciliation.csv")
print("Created: unknown_order_refunds.csv")
print("Created: unknown_order_complaints.csv")

print("\nFinal number of orders:", len(final_orders_df))
print("Final number of columns:", len(final_orders_df.columns))
