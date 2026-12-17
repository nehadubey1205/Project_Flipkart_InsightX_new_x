
# ============================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 4: CLEAN REFUNDS AND COMPLAINTS
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. DEFINE FILE PATHS
# ------------------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"


ORDERS_FILE = DATA_DIR / "orders.csv"

REFUNDS_FILE = DATA_DIR / "refunds.xlsx"
COMPLAINTS_FILE = DATA_DIR / "customer_complaints.json"
ORDERS_CLEAN_FILE = DATA_DIR / "orders_clean.csv"

# ------------------------------------------------------------
# 2. LOAD RAW DATASETS
# ------------------------------------------------------------

refunds_df = pd.read_excel(REFUNDS_FILE)

complaints_df = pd.read_json(COMPLAINTS_FILE)

# Load cleaned orders for checking order references
if not ORDERS_CLEAN_FILE.exists():
    raise FileNotFoundError(
        "orders_clean.csv not found. "
        "Complete Milestone 3 and export orders_clean.csv first."
    )

orders_clean = pd.read_csv(ORDERS_CLEAN_FILE)

print("=" * 70)
print("MILESTONE 4: REFUNDS AND COMPLAINTS CLEANING")
print("=" * 70)

print("\nRAW DATASET SHAPES")
print("Refunds:", refunds_df.shape)
print("Complaints:", complaints_df.shape)


# ------------------------------------------------------------
# 3. VALIDATE REQUIRED COLUMNS
# ------------------------------------------------------------

refund_columns = [
    "refund_id",
    "order_id",
    "refund_amount",
    "refund_date",
    "refund_status"
]

complaint_columns = [
    "complaint_id",
    "order_id",
    "customer_id",
    "complaint_date",
    "complaint_type",
    "complaint_status"
]

for col in refund_columns:
    if col not in refunds_df.columns:
        raise ValueError(f"Missing refund column: {col}")

for col in complaint_columns:
    if col not in complaints_df.columns:
        raise ValueError(f"Missing complaint column: {col}")


# ------------------------------------------------------------
# 4. CREATE WORKING COPIES
# ------------------------------------------------------------

refunds_work = refunds_df[refund_columns].copy()

complaints_work = complaints_df[complaint_columns].copy()


# ------------------------------------------------------------
# 5. STANDARDIZE IDENTIFIER FORMATS
# ------------------------------------------------------------

def clean_identifier(series):

    result = series.astype("string").str.strip()

    # Convert empty strings into missing values
    result = result.replace("", pd.NA)

    return result


refunds_work["refund_id"] = clean_identifier(
    refunds_work["refund_id"]
)

refunds_work["order_id"] = clean_identifier(
    refunds_work["order_id"]
)

complaints_work["complaint_id"] = clean_identifier(
    complaints_work["complaint_id"]
)

complaints_work["order_id"] = clean_identifier(
    complaints_work["order_id"]
)

complaints_work["customer_id"] = clean_identifier(
    complaints_work["customer_id"]
)


# ------------------------------------------------------------
# 6. DEFINE DUPLICATE CLEANING FUNCTION
# ------------------------------------------------------------


def remove_duplicate_ids(df, id_column):

    # Identify duplicate IDs, excluding missing IDs
    duplicate_mask = (
        df[id_column].notna()
        & df.duplicated(subset=[id_column], keep=False)
    )

    duplicate_records = df[duplicate_mask].copy()

    duplicate_id_count = (
        duplicate_records[id_column].nunique()
    )

    duplicate_row_count = len(duplicate_records)

    # Identify conflicting duplicate records
    conflicting_ids = []

    for record_id, group in duplicate_records.groupby(id_column):

        if group.nunique(dropna=False).gt(1).any():
            conflicting_ids.append(record_id)

    # Separate records with and without IDs
    identified_records = df[df[id_column].notna()].copy()

    unidentified_records = df[df[id_column].isna()].copy()

    # Remove duplicate IDs only from identified records
    identified_records = identified_records.drop_duplicates(
        subset=[id_column],
        keep="first"
    )

    # Preserve every record without an ID
    cleaned = pd.concat(
        [identified_records, unidentified_records],
        ignore_index=True
    )

    return (
        cleaned,
        duplicate_id_count,
        duplicate_row_count,
        len(conflicting_ids)
    )


# ------------------------------------------------------------
# 7. CLEAN REFUND DUPLICATES
# ------------------------------------------------------------

(
    refunds_work,
    refund_duplicate_ids,
    refund_duplicate_rows,
    refund_conflicting_ids
) = remove_duplicate_ids(
    refunds_work,
    "refund_id"
)


# ------------------------------------------------------------
# 8. CLEAN COMPLAINT DUPLICATES
# ------------------------------------------------------------

(
    complaints_work,
    complaint_duplicate_ids,
    complaint_duplicate_rows,
    complaint_conflicting_ids
) = remove_duplicate_ids(
    complaints_work,
    "complaint_id"
)


# ------------------------------------------------------------
# 9. STANDARDIZE REFUND STATUS
# ------------------------------------------------------------

def normalize_status(series, mapping):

    normalized = (
        series.astype("string")
        .str.strip()
        .str.casefold()
        .str.replace(r"\s+", " ", regex=True)
    )

    normalized = normalized.replace("", pd.NA)

    # Standardize recognized labels.
    # Preserve unknown labels in title case for review.
    result = normalized.map(mapping)

    result = result.fillna(normalized.str.title())

    return result


refund_status_mapping = {
    "pending": "Pending",
    "completed": "Completed",
    "complete": "Completed",
    "success": "Completed",
    "successful": "Completed",
    "failed": "Failed",
    "failure": "Failed"
}

refunds_work["refund_status"] = normalize_status(
    refunds_work["refund_status"],
    refund_status_mapping
)


# ------------------------------------------------------------
# 10. STANDARDIZE COMPLAINT STATUS
# ------------------------------------------------------------

complaint_status_mapping = {
    "open": "Open",
    "in progress": "In Progress",
    "in-progress": "In Progress",
    "inprogress": "In Progress",
    "resolved": "Resolved",
    "closed": "Resolved"
}

complaints_work["complaint_status"] = normalize_status(
    complaints_work["complaint_status"],
    complaint_status_mapping
)


# ------------------------------------------------------------
# 11. CLEAN REFUND AMOUNTS
# ------------------------------------------------------------

refund_amount_values = (
    refunds_work["refund_amount"]
    .astype("string")
    .str.replace(",", "", regex=False)
    .str.replace("₹", "", regex=False)
    .str.replace(r"(?i)^rs\.?\s*", "", regex=True)
    .str.strip()
)

refunds_work["refund_amount"] = pd.to_numeric(
    refund_amount_values,
    errors="coerce"
)

invalid_refund_amounts = (
    refunds_work["refund_amount"].isna().sum()
)

negative_refund_amounts = (
    refunds_work["refund_amount"].lt(0).sum()
)


# ------------------------------------------------------------
# 12. CONVERT EVENT DATES
# ------------------------------------------------------------

refunds_work["refund_date"] = pd.to_datetime(
    refunds_work["refund_date"],
    errors="coerce"
)

complaints_work["complaint_date"] = pd.to_datetime(
    complaints_work["complaint_date"],
    errors="coerce"
)

invalid_refund_dates = (
    refunds_work["refund_date"].isna().sum()
)

invalid_complaint_dates = (
    complaints_work["complaint_date"].isna().sum()
)


# ------------------------------------------------------------
# 13. IDENTIFY MISSING ORDER LINKS
# ------------------------------------------------------------

valid_order_ids = set(
    clean_identifier(orders_clean["order_id"])
    .dropna()
)

# Missing order IDs
refund_missing_order_ids = (
    refunds_work["order_id"].isna().sum()
)

complaint_missing_order_ids = (
    complaints_work["order_id"].isna().sum()
)

# Non-missing IDs that do not match any cleaned order
refund_unmatched_orders = (
    refunds_work["order_id"].notna()
    & ~refunds_work["order_id"].isin(valid_order_ids)
)

complaint_unmatched_orders = (
    complaints_work["order_id"].notna()
    & ~complaints_work["order_id"].isin(valid_order_ids)
)

refund_unmatched_count = refund_unmatched_orders.sum()

complaint_unmatched_count = complaint_unmatched_orders.sum()


# ------------------------------------------------------------
# 14. CREATE FINAL CLEAN DATASETS
# ------------------------------------------------------------

refunds_clean = refunds_work[refund_columns].copy()

complaints_clean = complaints_work[complaint_columns].copy()

refunds_clean = refunds_clean.reset_index(drop=True)

complaints_clean = complaints_clean.reset_index(drop=True)


# ------------------------------------------------------------
# 15. CREATE BEFORE / AFTER QUALITY SUMMARY
# ------------------------------------------------------------

quality_summary = pd.DataFrame({

    "Metric": [
        "Total records",
        "Duplicate IDs",
        "Duplicate rows involved",
        "Conflicting duplicate IDs",
        "Missing record IDs",
        "Missing order IDs",
        "Unmatched order IDs",
        "Missing or invalid dates"
    ],

    "Refunds Before": [
        len(refunds_df),
        refunds_df["refund_id"].duplicated().sum(),
        refund_duplicate_rows,
        refund_conflicting_ids,
        refunds_df["refund_id"].isna().sum(),
        refunds_df["order_id"].isna().sum(),
        "Not checked",
        pd.to_datetime(
            refunds_df["refund_date"],
            errors="coerce"
        ).isna().sum()
    ],

    "Refunds After": [
        len(refunds_clean),
        refunds_clean["refund_id"].duplicated().sum(),
        0,
        refund_conflicting_ids,
        refunds_clean["refund_id"].isna().sum(),
        refunds_clean["order_id"].isna().sum(),
        refund_unmatched_count,
        refunds_clean["refund_date"].isna().sum()
    ],

    "Complaints Before": [
        len(complaints_df),
        complaints_df["complaint_id"].duplicated().sum(),
        complaint_duplicate_rows,
        complaint_conflicting_ids,
        complaints_df["complaint_id"].isna().sum(),
        complaints_df["order_id"].isna().sum(),
        "Not checked",
        pd.to_datetime(
            complaints_df["complaint_date"],
            errors="coerce"
        ).isna().sum()
    ],

    "Complaints After": [
        len(complaints_clean),
        complaints_clean["complaint_id"].duplicated().sum(),
        0,
        complaint_conflicting_ids,
        complaints_clean["complaint_id"].isna().sum(),
        complaints_clean["order_id"].isna().sum(),
        complaint_unmatched_count,
        complaints_clean["complaint_date"].isna().sum()
    ]
})

print("\n" + "=" * 70)
print("BEFORE / AFTER DATA QUALITY SUMMARY")
print("=" * 70)

print(quality_summary.to_string(index=False))


# ------------------------------------------------------------
# 16. DISPLAY REFUND STATUS DISTRIBUTION
# ------------------------------------------------------------

print("\nREFUND STATUS DISTRIBUTION")

print(
    refunds_clean["refund_status"]
    .value_counts(dropna=False)
    .to_string()
)


# ------------------------------------------------------------
# 17. DISPLAY COMPLAINT STATUS DISTRIBUTION
# ------------------------------------------------------------

print("\nCOMPLAINT STATUS DISTRIBUTION")

print(
    complaints_clean["complaint_status"]
    .value_counts(dropna=False)
    .to_string()
)


# ------------------------------------------------------------
# 18. DISPLAY COMPLAINT TYPE DISTRIBUTION
# ------------------------------------------------------------

print("\nCOMPLAINT TYPE DISTRIBUTION")

print(
    complaints_clean["complaint_type"]
    .value_counts(dropna=False)
    .to_string()
)


# ------------------------------------------------------------
# 19. FINAL DATASET REVIEW
# ------------------------------------------------------------

print("\nREFUNDS CLEAN SHAPE:", refunds_clean.shape)

print("COMPLAINTS CLEAN SHAPE:", complaints_clean.shape)

print("\nREFUNDS CLEAN SAMPLE")

print(refunds_clean.head().to_string(index=False))

print("\nCOMPLAINTS CLEAN SAMPLE")

print(complaints_clean.head().to_string(index=False))


# ------------------------------------------------------------
# 20. SAVE CLEAN DATASETS
# ------------------------------------------------------------

refunds_clean.to_csv(
    DATA_DIR / "refunds_clean.csv",
    index=False
)

complaints_clean.to_csv(
    DATA_DIR / "complaints_clean.csv",
    index=False
)

# Save the quality report
quality_summary.to_csv(
    DATA_DIR / "milestone_4_quality_summary.csv",
    index=False
)

print("\n" + "=" * 70)
print("MILESTONE 4 COMPLETED")
print("=" * 70)

print("Saved: refunds_clean.csv")
print("Saved: complaints_clean.csv")
print("Saved: milestone_4_quality_summary.csv")
