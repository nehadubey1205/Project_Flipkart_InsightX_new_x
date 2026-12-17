
# ============================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 7: CUSTOMER COMPLAINT ANALYSIS
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. DEFINE FILE PATHS
# ------------------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"

COMPLAINTS_FILE = DATA_DIR / "complaints_clean.csv"

if not COMPLAINTS_FILE.exists():
    raise FileNotFoundError(
        "complaints_clean.csv not found. "
        "Complete Milestone 4 first."
    )

# ------------------------------------------------------------
# 2. LOAD CLEANED COMPLAINT DATA
# ------------------------------------------------------------

complaints_clean = pd.read_csv(
    COMPLAINTS_FILE,
    dtype={
        "complaint_id": "string",
        "order_id": "string",
        "customer_id": "string"
    }
)

print("=" * 70)
print("MILESTONE 7: CUSTOMER COMPLAINT ANALYSIS")
print("=" * 70)

print("\nCOMPLAINT DATASET SHAPE:", complaints_clean.shape)

print("\nDATASET SAMPLE")

print(complaints_clean.head().to_string(index=False))


# ------------------------------------------------------------
# 3. VALIDATE REQUIRED COLUMNS
# ------------------------------------------------------------

required_columns = [
    "complaint_id",
    "order_id",
    "customer_id",
    "complaint_date",
    "complaint_type",
    "complaint_status"
]

missing_columns = [
    col for col in required_columns
    if col not in complaints_clean.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )


# ------------------------------------------------------------
# 4. STANDARDIZE IDENTIFIERS AND TEXT FIELDS
# ------------------------------------------------------------

for col in ["complaint_id", "order_id", "customer_id"]:

    complaints_clean[col] = (
        complaints_clean[col]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

# Standardize complaint status
complaints_clean["complaint_status"] = (
    complaints_clean["complaint_status"]
    .astype("string")
    .str.strip()
    .str.casefold()
    .str.replace(r"\s+", " ", regex=True)
)

complaint_status_mapping = {
    "open": "Open",
    "in progress": "In Progress",
    "in-progress": "In Progress",
    "inprogress": "In Progress",
    "resolved": "Resolved",
    "closed": "Resolved"
}

complaints_clean["complaint_status"] = (
    complaints_clean["complaint_status"]
    .map(complaint_status_mapping)
    .fillna(
        complaints_clean["complaint_status"].str.title()
    )
)

# Standardize complaint category formatting
complaints_clean["complaint_type"] = (
    complaints_clean["complaint_type"]
    .astype("string")
    .str.strip()
    .str.replace(r"\s+", " ", regex=True)
    .str.title()
    .replace("", pd.NA)
)

# Convert complaint dates
complaints_clean["complaint_date"] = pd.to_datetime(
    complaints_clean["complaint_date"],
    errors="coerce"
)


# ------------------------------------------------------------
# 5. COMPLAINT STATUS SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("1. COMPLAINT STATUS DISTRIBUTION")
print("=" * 70)

complaint_status_summary = (
    complaints_clean["complaint_status"]
    .value_counts(dropna=False)
    .rename_axis("complaint_status")
    .reset_index(name="complaint_count")
)

if len(complaints_clean) > 0:

    complaint_status_summary["percentage"] = (
        complaint_status_summary["complaint_count"]
        / len(complaints_clean) * 100
    ).round(2)

print(complaint_status_summary.to_string(index=False))


# ------------------------------------------------------------
# 6. IDENTIFY UNRESOLVED COMPLAINTS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("2. UNRESOLVED COMPLAINT ANALYSIS")
print("=" * 70)

# Open and In Progress complaints are unresolved
unresolved_complaints = complaints_clean[
    complaints_clean["complaint_status"].isin(
        ["Open", "In Progress"]
    )
].copy()

open_complaints = complaints_clean[
    complaints_clean["complaint_status"] == "Open"
].copy()

in_progress_complaints = complaints_clean[
    complaints_clean["complaint_status"] == "In Progress"
].copy()

print(
    "Total unresolved complaints:",
    len(unresolved_complaints)
)

print(
    "Open complaints:",
    len(open_complaints)
)

print(
    "In Progress complaints:",
    len(in_progress_complaints)
)

print(
    "Resolved complaints:",
    complaints_clean["complaint_status"].eq("Resolved").sum()
)


# ------------------------------------------------------------
# 7. COMPLAINT CATEGORY ANALYSIS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("3. COMPLAINT CATEGORY ANALYSIS")
print("=" * 70)

complaint_category_summary = (
    complaints_clean
    .groupby("complaint_type", dropna=False)
    .agg(
        total_complaints=("complaint_id", "size"),
        unresolved_complaints=(
            "complaint_status",
            lambda x: x.isin(["Open", "In Progress"]).sum()
        ),
        open_complaints=(
            "complaint_status",
            lambda x: x.eq("Open").sum()
        ),
        resolved_complaints=(
            "complaint_status",
            lambda x: x.eq("Resolved").sum()
        )
    )
    .reset_index()
    .sort_values(
        by="total_complaints",
        ascending=False
    )
)

print("\nALL COMPLAINT CATEGORIES")

print(
    complaint_category_summary.to_string(index=False)
)


# ------------------------------------------------------------
# 8. IDENTIFY LEADING COMPLAINT CATEGORIES
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("4. TOP FIVE COMPLAINT CATEGORIES")
print("=" * 70)

top_5_complaint_categories = (
    complaint_category_summary
    .head(5)
    .copy()
)

print(
    top_5_complaint_categories.to_string(index=False)
)


# ------------------------------------------------------------
# 9. AGGREGATE COMPLAINTS AT ORDER LEVEL
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("5. COMPLAINT AGGREGATION BY ORDER")
print("=" * 70)

# Exclude missing order IDs from order-level aggregation.
# Keep them in complaints_clean for separate investigation.
linked_complaints = complaints_clean[
    complaints_clean["order_id"].notna()
].copy()

# Create open complaint indicator
linked_complaints["is_open"] = (
    linked_complaints["complaint_status"]
    .eq("Open")
    .astype(int)
)

# Aggregate complaint records by order
complaints_by_order = (
    linked_complaints
    .groupby("order_id")
    .agg(
        complaint_count=("order_id", "size"),
        open_complaint_count=("is_open", "sum")
    )
    .reset_index()
)

print(
    "Orders with complaint records:",
    complaints_by_order["order_id"].nunique()
)

print(
    "Total linked complaint records:",
    complaints_by_order["complaint_count"].sum()
)

print("\nCOMPLAINTS BY ORDER SAMPLE")

print(
    complaints_by_order.head(10).to_string(index=False)
)

# Verify one row per order
assert complaints_by_order["order_id"].is_unique


# ------------------------------------------------------------
# 10. IDENTIFY REPEATED COMPLAINT ORDERS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("6. REPEATED COMPLAINT ORDERS")
print("=" * 70)

# Orders having more than one distinct complaint record
repeated_order_complaints = (
    complaints_by_order[
        complaints_by_order["complaint_count"] > 1
    ]
    .sort_values(
        by="complaint_count",
        ascending=False
    )
    .copy()
)

print(
    "Orders with multiple complaints:",
    len(repeated_order_complaints)
)

print("\nREPEATED ORDER CASES")

print(
    repeated_order_complaints.head(20)
    .to_string(index=False)
)


# ------------------------------------------------------------
# 11. IDENTIFY REPEATED CUSTOMER CONTACTS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("7. REPEATED CUSTOMER CONTACT ANALYSIS")
print("=" * 70)

# A customer may complain about different orders.
# We count distinct complaint records by customer.
linked_customer_complaints = complaints_clean[
    complaints_clean["customer_id"].notna()
].copy()

repeated_customer_summary = (
    linked_customer_complaints
    .groupby("customer_id")
    .agg(
        complaint_count=("complaint_id", "size"),

        distinct_orders=(
            "order_id",
            "nunique"
        ),

        open_complaint_count=(
            "complaint_status",
            lambda x: x.eq("Open").sum()
        ),

        unresolved_complaint_count=(
            "complaint_status",
            lambda x: x.isin(
                ["Open", "In Progress"]
            ).sum()
        )
    )
    .reset_index()
    .sort_values(
        by="complaint_count",
        ascending=False
    )
)

# Keep customers with more than one complaint
repeated_customer_cases = (
    repeated_customer_summary[
        repeated_customer_summary["complaint_count"] > 1
    ].copy()
)

print(
    "Customers with multiple complaints:",
    len(repeated_customer_cases)
)

print("\nREPEATED CUSTOMER CASES")

print(
    repeated_customer_cases.head(20)
    .to_string(index=False)
)


# ------------------------------------------------------------
# 12. IDENTIFY COMPLAINTS WITH MISSING ORDER LINKS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("8. COMPLAINT DATA LINKAGE QUALITY")
print("=" * 70)

missing_order_links = complaints_clean[
    complaints_clean["order_id"].isna()
].copy()

missing_customer_ids = complaints_clean[
    complaints_clean["customer_id"].isna()
].copy()

missing_complaint_ids = complaints_clean[
    complaints_clean["complaint_id"].isna()
].copy()

print(
    "Complaints with missing order IDs:",
    len(missing_order_links)
)

print(
    "Complaints with missing customer IDs:",
    len(missing_customer_ids)
)

print(
    "Complaints with missing complaint IDs:",
    len(missing_complaint_ids)
)


# ------------------------------------------------------------
# 13. CREATE COMPLAINT ANALYSIS SUMMARY
# ------------------------------------------------------------

complaint_analysis_summary = pd.DataFrame({

    "Metric": [
        "Total complaint records",
        "Total distinct complaint IDs",
        "Orders with complaint records",
        "Orders with multiple complaints",
        "Customers with multiple complaints",
        "Total open complaints",
        "Total in-progress complaints",
        "Total unresolved complaints",
        "Total resolved complaints",
        "Complaints with missing order IDs",
        "Complaints with missing customer IDs",
        "Complaints with missing dates"
    ],

    "Value": [
        len(complaints_clean),
        complaints_clean["complaint_id"].nunique(),
        complaints_by_order["order_id"].nunique(),
        len(repeated_order_complaints),
        len(repeated_customer_cases),
        len(open_complaints),
        len(in_progress_complaints),
        len(unresolved_complaints),
        complaints_clean["complaint_status"].eq("Resolved").sum(),
        len(missing_order_links),
        len(missing_customer_ids),
        complaints_clean["complaint_date"].isna().sum()
    ]
})

print("\n" + "=" * 70)
print("9. FINAL COMPLAINT ANALYSIS SUMMARY")
print("=" * 70)

print(
    complaint_analysis_summary.to_string(index=False)
)


# ------------------------------------------------------------
# 14. SAVE OUTPUT DATASETS
# ------------------------------------------------------------

complaints_by_order.to_csv(
    DATA_DIR / "complaints_by_order.csv",
    index=False
)

complaint_status_summary.to_csv(
    DATA_DIR / "complaint_status_summary.csv",
    index=False
)

complaint_category_summary.to_csv(
    DATA_DIR / "complaint_category_summary.csv",
    index=False
)

top_5_complaint_categories.to_csv(
    DATA_DIR / "top_5_complaint_categories.csv",
    index=False
)

repeated_order_complaints.to_csv(
    DATA_DIR / "repeated_order_complaints.csv",
    index=False
)

repeated_customer_cases.to_csv(
    DATA_DIR / "repeated_customer_cases.csv",
    index=False
)

complaint_analysis_summary.to_csv(
    DATA_DIR / "milestone_7_complaint_summary.csv",
    index=False
)

print("\n" + "=" * 70)
print("MILESTONE 7 COMPLETED SUCCESSFULLY")
print("=" * 70)

print("Created: complaints_by_order.csv")
print("Created: complaint_status_summary.csv")
print("Created: complaint_category_summary.csv")
print("Created: top_5_complaint_categories.csv")
print("Created: repeated_order_complaints.csv")
print("Created: repeated_customer_cases.csv")
print("Created: milestone_7_complaint_summary.csv")
