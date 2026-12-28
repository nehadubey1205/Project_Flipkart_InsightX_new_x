
# ============================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 6: CONNECT REFUNDS TO ORIGINAL ORDERS
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. DEFINE FILE PATHS
# ------------------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"

ORDERS_FILE = DATA_DIR / "orders_clean.csv"
REFUNDS_FILE = DATA_DIR / "refunds_clean.csv"

# ------------------------------------------------------------
# 2. LOAD CLEANED DATASETS
# ------------------------------------------------------------

orders_clean = pd.read_csv(
    ORDERS_FILE,
    dtype={"order_id": "string"}
)

refunds_clean = pd.read_csv(
    REFUNDS_FILE,
    dtype={"order_id": "string"}
)

print("=" * 70)
print("MILESTONE 6: REFUND AND ORDER INTEGRATION")
print("=" * 70)

print("\nORDERS SHAPE:", orders_clean.shape)
print("REFUNDS SHAPE:", refunds_clean.shape)


# ------------------------------------------------------------
# 3. VALIDATE REQUIRED COLUMNS
# ------------------------------------------------------------

required_order_columns = [
    "order_id",
    "customer_id",
    "customer_city",
    "order_date",
    "product_category",
    "order_amount",
    "order_status"
]

required_refund_columns = [
    "refund_id",
    "order_id",
    "refund_amount",
    "refund_date",
    "refund_status"
]

for col in required_order_columns:
    if col not in orders_clean.columns:
        raise ValueError(f"Missing order column: {col}")

for col in required_refund_columns:
    if col not in refunds_clean.columns:
        raise ValueError(f"Missing refund column: {col}")


# ------------------------------------------------------------
# 4. STANDARDIZE JOINING FIELDS
# ------------------------------------------------------------

orders_clean["order_id"] = (
    orders_clean["order_id"]
    .astype("string")
    .str.strip()
)

refunds_clean["order_id"] = (
    refunds_clean["order_id"]
    .astype("string")
    .str.strip()
)

# Check order uniqueness before merging
if orders_clean["order_id"].isna().any():
    raise ValueError(
        "Orders dataset contains missing order IDs."
    )

if orders_clean["order_id"].duplicated().any():
    raise ValueError(
        "Orders dataset contains duplicate order IDs. "
        "Complete Milestone 3 again before merging."
    )

# Refund IDs with missing order links cannot be aggregated
refunds_linked = refunds_clean.loc[
    refunds_clean["order_id"].notna()
].copy()

# Ensure refund amounts are numeric
refunds_linked["refund_amount"] = pd.to_numeric(
    refunds_linked["refund_amount"],
    errors="coerce"
)

# Standardize refund status
refunds_linked["refund_status"] = (
    refunds_linked["refund_status"]
    .astype("string")
    .str.strip()
    .str.casefold()
)


# ------------------------------------------------------------
# 5. REFUND STATUS SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("1. REFUND STATUS SUMMARY")
print("=" * 70)

refund_status_summary = (
    refunds_clean["refund_status"]
    .astype("string")
    .str.strip()
    .str.casefold()
    .value_counts(dropna=False)
    .rename_axis("refund_status")
    .reset_index(name="refund_count")
)

refund_status_summary["percentage"] = (
    refund_status_summary["refund_count"]
    / len(refunds_clean) * 100
).round(2) if len(refunds_clean) > 0 else 0

print(refund_status_summary.to_string(index=False))


# ------------------------------------------------------------
# 6. IDENTIFY PENDING AND FAILED REFUNDS
# ------------------------------------------------------------

problematic_statuses = ["pending", "failed"]

problematic_refunds = refunds_linked[
    refunds_linked["refund_status"].isin(
        problematic_statuses
    )
].copy()

print("\nPENDING AND FAILED REFUND ANALYSIS")

print(
    "Pending refunds:",
    refunds_linked["refund_status"].eq("pending").sum()
)

print(
    "Failed refunds:",
    refunds_linked["refund_status"].eq("failed").sum()
)

print(
    "Total pending/failed requests:",
    len(problematic_refunds)
)


# ------------------------------------------------------------
# 7. AGGREGATE REFUNDS AT ORDER LEVEL
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("2. REFUND AGGREGATION BY ORDER")
print("=" * 70)

# Create indicator for pending or failed refund requests
refunds_linked["is_pending_or_failed"] = (
    refunds_linked["refund_status"]
    .isin(problematic_statuses)
    .astype(int)
)

# Group refunds by order_id
refunds_by_order = (
    refunds_linked
    .groupby("order_id")
    .agg(
        refund_count=("refund_id", "count"),

        total_refund_amount=(
            "refund_amount",
            lambda x: x.sum(min_count=1)
        ),

        pending_or_failed_refund_count=(
            "is_pending_or_failed",
            "sum"
        )
    )
    .reset_index()
)

# Count of unique orders with refund records
print(
    "Orders with refund requests:",
    refunds_by_order["order_id"].nunique()
)

print(
    "Total aggregated refund records:",
    refunds_by_order["refund_count"].sum()
)

print("\nREFUNDS BY ORDER SAMPLE")

print(refunds_by_order.head(10).to_string(index=False))


# ------------------------------------------------------------
# 8. JOIN REFUNDS TO ALL ORIGINAL ORDERS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("3. JOIN ORDERS WITH REFUNDS")
print("=" * 70)

orders_refunds_df = orders_clean.merge(
    refunds_by_order,
    on="order_id",
    how="left",
    validate="one_to_one"
)

# Orders without refund requests should have count = 0
count_columns = [
    "refund_count",
    "pending_or_failed_refund_count"
]

orders_refunds_df[count_columns] = (
    orders_refunds_df[count_columns]
    .fillna(0)
    .astype("int64")
)

# Fill zero amount only when there was no refund request.
# If requests exist but every amount is missing, preserve NaN.
no_refund_mask = orders_refunds_df["refund_count"].eq(0)

orders_refunds_df.loc[
    no_refund_mask,
    "total_refund_amount"
] = 0

print("Original order count:", len(orders_clean))

print("Integrated order count:", len(orders_refunds_df))

print(
    "Orders without refund requests:",
    orders_refunds_df["refund_count"].eq(0).sum()
)

print(
    "Orders with refund requests:",
    orders_refunds_df["refund_count"].gt(0).sum()
)

# Verify one row per order
assert orders_refunds_df["order_id"].is_unique

assert len(orders_refunds_df) == len(orders_clean)


# ------------------------------------------------------------
# 9. COMPARE REFUND AMOUNT WITH ORDER AMOUNT
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("4. REFUND AMOUNT VS ORDER AMOUNT")
print("=" * 70)

orders_refunds_df["order_amount"] = pd.to_numeric(
    orders_refunds_df["order_amount"],
    errors="coerce"
)

# Difference between order value and requested refund amount
orders_refunds_df["amount_remaining_after_refund_request"] = (
    orders_refunds_df["order_amount"]
    - orders_refunds_df["total_refund_amount"]
)

# Requested refund as percentage of order amount
orders_refunds_df["refund_percentage_of_order"] = (
    orders_refunds_df["total_refund_amount"]
    .div(
        orders_refunds_df["order_amount"].where(
            orders_refunds_df["order_amount"].gt(0)
        )
    )
    .mul(100)
    .round(2)
)

# Identify cases where requested refund exceeds order amount
orders_refunds_df["refund_exceeds_order_amount"] = (
    orders_refunds_df["total_refund_amount"].notna()
    & orders_refunds_df["order_amount"].notna()
    & (
        orders_refunds_df["total_refund_amount"]
        > orders_refunds_df["order_amount"]
    )
)

print("\nREFUND COMPARISON SAMPLE")

comparison_columns = [
    "order_id",
    "order_amount",
    "refund_count",
    "total_refund_amount",
    "refund_percentage_of_order",
    "amount_remaining_after_refund_request",
    "refund_exceeds_order_amount"
]

print(
    orders_refunds_df[comparison_columns]
    .head(10)
    .to_string(index=False)
)


# ------------------------------------------------------------
# 10. IDENTIFY HIGH-VALUE REFUND CASES
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("5. HIGH-VALUE REFUND CASE ANALYSIS")
print("=" * 70)

# Use the 90th percentile of positive requested refund totals
# as a transparent, data-driven high-value threshold.

positive_refund_totals = (
    orders_refunds_df.loc[
        orders_refunds_df["total_refund_amount"].gt(0),
        "total_refund_amount"
    ]
)

if not positive_refund_totals.empty:

    high_value_threshold = positive_refund_totals.quantile(0.90)

    high_value_refunds = (
        orders_refunds_df[
            orders_refunds_df["total_refund_amount"]
            >= high_value_threshold
        ]
        .sort_values(
            "total_refund_amount",
            ascending=False
        )
        .copy()
    )

    print(
        "High-value threshold (90th percentile):",
        round(high_value_threshold, 2)
    )

    print(
        "Number of high-value refund cases:",
        len(high_value_refunds)
    )

    print("\nHIGH-VALUE REFUND CASES")

    print(
        high_value_refunds[comparison_columns]
        .head(20)
        .to_string(index=False)
    )

else:

    high_value_threshold = None

    high_value_refunds = orders_refunds_df.iloc[0:0].copy()

    print("No positive refund amounts available for analysis.")


# ------------------------------------------------------------
# 11. IDENTIFY REFUND AMOUNT EXCEEDING ORDER VALUE
# ------------------------------------------------------------

print("\nREFUNDS EXCEEDING ORIGINAL ORDER AMOUNT")

refund_exceeds_order = orders_refunds_df[
    orders_refunds_df["refund_exceeds_order_amount"]
].copy()

print(
    "Number of cases:",
    len(refund_exceeds_order)
)

if not refund_exceeds_order.empty:

    print(
        refund_exceeds_order[comparison_columns]
        .to_string(index=False)
    )


# ------------------------------------------------------------
# 12. IDENTIFY ORDERS WITH PENDING OR FAILED REFUNDS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("6. ORDERS REQUIRING REFUND FOLLOW-UP")
print("=" * 70)

refund_followup_cases = orders_refunds_df[
    orders_refunds_df["pending_or_failed_refund_count"] > 0
].copy()

refund_followup_cases = refund_followup_cases.sort_values(
    by="pending_or_failed_refund_count",
    ascending=False
)

print(
    "Orders requiring refund follow-up:",
    len(refund_followup_cases)
)

print(
    refund_followup_cases[
        [
            "order_id",
            "order_amount",
            "refund_count",
            "total_refund_amount",
            "pending_or_failed_refund_count"
        ]
    ].head(20).to_string(index=False)
)


# ------------------------------------------------------------
# 13. CREATE FINAL REFUND SUMMARY
# ------------------------------------------------------------

refund_summary = pd.DataFrame({

    "Metric": [
        "Total original orders",
        "Orders with refund requests",
        "Orders without refund requests",
        "Total refund requests",
        "Pending refund requests",
        "Failed refund requests",
        "Orders with pending/failed refunds",
        "Total requested refund amount",
        "High-value refund threshold",
        "High-value refund cases",
        "Refunds exceeding order amount"
    ],

    "Value": [
        len(orders_clean),
        orders_refunds_df["refund_count"].gt(0).sum(),
        orders_refunds_df["refund_count"].eq(0).sum(),
        len(refunds_clean),
        refunds_clean["refund_status"].astype("string").str.strip().str.casefold().eq("pending").sum(),
        refunds_clean["refund_status"].astype("string").str.strip().str.casefold().eq("failed").sum(),
        len(refund_followup_cases),
        refunds_clean["refund_amount"].sum(min_count=1),
        high_value_threshold,
        len(high_value_refunds),
        len(refund_exceeds_order)
    ]
})

print("\n" + "=" * 70)
print("7. FINAL REFUND SUMMARY")
print("=" * 70)

print(refund_summary.to_string(index=False))


# ------------------------------------------------------------
# 14. SAVE OUTPUT DATASETS
# ------------------------------------------------------------

refunds_by_order.to_csv(
    DATA_DIR / "refunds_by_order.csv",
    index=False
)

orders_refunds_df.to_csv(
    DATA_DIR / "orders_refunds_df.csv",
    index=False
)

refund_status_summary.to_csv(
    DATA_DIR / "refund_status_summary.csv",
    index=False
)

high_value_refunds.to_csv(
    DATA_DIR / "high_value_refunds.csv",
    index=False
)

refund_summary.to_csv(
    DATA_DIR / "milestone_6_refund_summary.csv",
    index=False
)

print("\n" + "=" * 70)
print("MILESTONE 6 COMPLETED SUCCESSFULLY")
print("=" * 70)

print("Created: refunds_by_order.csv")
print("Created: orders_refunds_df.csv")
print("Created: refund_status_summary.csv")
print("Created: high_value_refunds.csv")
print("Created: milestone_6_refund_summary.csv")
