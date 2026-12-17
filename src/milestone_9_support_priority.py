
# ============================================================
# MILESTONE 9: IDENTIFY HIGH-PRIORITY SUPPORT CASES
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. LOAD FINAL CONSOLIDATED DATASET
# ------------------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"

FINAL_ORDERS_FILE = DATA_DIR / "final_orders_df.csv"
ORDERS_FILE = DATA_DIR / "orders_clean.csv"

final_orders_df = pd.read_csv(
    FINAL_ORDERS_FILE,
    dtype={"order_id": "string"}
)

orders_clean = pd.read_csv(
    ORDERS_FILE,
    dtype={"order_id": "string"}
)

print("=" * 65)
print("MILESTONE 9: SUPPORT PRIORITY ANALYSIS")
print("=" * 65)

print("Dataset shape:", final_orders_df.shape)


# ------------------------------------------------------------
# 2. VALIDATE REQUIRED COLUMNS
# ------------------------------------------------------------

required_columns = [
    "order_id",
    "order_status",
    "delivery_delay_days",
    "pending_or_failed_refund_count",
    "complaint_count"
]

missing_columns = [
    col for col in required_columns
    if col not in final_orders_df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")


# ------------------------------------------------------------
# 3. IDENTIFY INCOMPLETE DELIVERY INFORMATION
# ------------------------------------------------------------

# Load original delivery dates
delivery_dates = orders_clean[
    [
        "order_id",
        "promised_delivery_date",
        "actual_delivery_date"
    ]
].copy()

delivery_dates["promised_delivery_date"] = pd.to_datetime(
    delivery_dates["promised_delivery_date"],
    errors="coerce"
)

delivery_dates["actual_delivery_date"] = pd.to_datetime(
    delivery_dates["actual_delivery_date"],
    errors="coerce"
)

# Merge delivery dates into final dataset
final_orders_df = final_orders_df.merge(
    delivery_dates,
    on="order_id",
    how="left",
    validate="one_to_one"
)

# Standardize order status
final_orders_df["order_status"] = (
    final_orders_df["order_status"]
    .astype("string")
    .str.strip()
    .str.casefold()
)

# Identify delivered orders
delivered = final_orders_df["order_status"].eq("delivered")

# Incomplete delivery information:
# 1. Missing promised date
# 2. Delivered order with missing actual date

final_orders_df["delivery_info_incomplete"] = (
    final_orders_df["promised_delivery_date"].isna()
    |
    (
        delivered
        & final_orders_df["actual_delivery_date"].isna()
    )
)

incomplete_delivery_records = final_orders_df[
    final_orders_df["delivery_info_incomplete"]
].copy()

print("\nIncomplete delivery records:",
      len(incomplete_delivery_records))


# ------------------------------------------------------------
# 4. IDENTIFY ORDERS DELIVERED MORE THAN THREE DAYS LATE
# ------------------------------------------------------------

final_orders_df["delivery_delay_days"] = pd.to_numeric(
    final_orders_df["delivery_delay_days"],
    errors="coerce"
)

final_orders_df["delayed_over_3_days"] = (
    delivered
    & final_orders_df["delivery_delay_days"].gt(3)
).fillna(False)

print("\nOrders delayed more than 3 days:",
      final_orders_df["delayed_over_3_days"].sum())


# ------------------------------------------------------------
# 5. IDENTIFY PENDING OR FAILED REFUNDS
# ------------------------------------------------------------

final_orders_df["pending_or_failed_refund_count"] = pd.to_numeric(
    final_orders_df["pending_or_failed_refund_count"],
    errors="coerce"
)

final_orders_df["refund_needs_attention"] = (
    final_orders_df["pending_or_failed_refund_count"].gt(0)
).fillna(False)

print("Orders with pending/failed refunds:",
      final_orders_df["refund_needs_attention"].sum())


# ------------------------------------------------------------
# 6. IDENTIFY MULTIPLE CUSTOMER COMPLAINTS
# ------------------------------------------------------------

final_orders_df["complaint_count"] = pd.to_numeric(
    final_orders_df["complaint_count"],
    errors="coerce"
)

final_orders_df["repeated_complaints"] = (
    final_orders_df["complaint_count"].gt(1)
).fillna(False)

print("Orders with multiple complaints:",
      final_orders_df["repeated_complaints"].sum())


# ------------------------------------------------------------
# 7. COUNT ISSUE CONDITIONS FOR EACH ORDER
# ------------------------------------------------------------

signal_columns = [
    "delayed_over_3_days",
    "refund_needs_attention",
    "repeated_complaints"
]

final_orders_df["issue_signal_count"] = (
    final_orders_df[signal_columns].sum(axis=1)
)

print("\nIssue signal distribution:")

print(
    final_orders_df["issue_signal_count"]
    .value_counts()
    .sort_index()
)


# ------------------------------------------------------------
# 8. CLASSIFY SUPPORT PRIORITY
# ------------------------------------------------------------

def assign_priority(signal_count):

    if signal_count >= 2:
        return "High"

    elif signal_count == 1:
        return "Medium"

    else:
        return "Low"


final_orders_df["support_priority"] = (
    final_orders_df["issue_signal_count"]
    .apply(assign_priority)
)

print("\nSupport priority classification completed.")


# ------------------------------------------------------------
# 9. PRIORITY DISTRIBUTION SUMMARY
# ------------------------------------------------------------

priority_summary = (
    final_orders_df["support_priority"]
    .value_counts()
    .reindex(["High", "Medium", "Low"], fill_value=0)
    .rename_axis("support_priority")
    .reset_index(name="order_count")
)

priority_summary["percentage"] = (
    priority_summary["order_count"]
    / len(final_orders_df) * 100
).round(2) if len(final_orders_df) else 0

print("\n" + "=" * 65)
print("PRIORITY DISTRIBUTION")
print("=" * 65)

print(priority_summary.to_string(index=False))


# ------------------------------------------------------------
# 10. DISPLAY TOP TEN HIGH-PRIORITY ORDERS
# ------------------------------------------------------------

high_priority_cases = final_orders_df[
    final_orders_df["support_priority"] == "High"
].copy()

high_priority_cases = high_priority_cases.sort_values(
    by=[
        "issue_signal_count",
        "delivery_delay_days"
    ],
    ascending=[False, False],
    na_position="last"
)

top_10_high_priority = high_priority_cases.head(10)

print("\n" + "=" * 65)
print("TOP 10 HIGH-PRIORITY ORDERS")
print("=" * 65)

display_columns = [
    "order_id",
    "customer_id",
    "customer_city",
    "order_status",
    "delivery_delay_days",
    "pending_or_failed_refund_count",
    "complaint_count",
    "delayed_over_3_days",
    "refund_needs_attention",
    "repeated_complaints",
    "issue_signal_count",
    "support_priority"
]

print(
    top_10_high_priority[display_columns]
    .to_string(index=False)
)


# ------------------------------------------------------------
# 11. DISPLAY INCOMPLETE DELIVERY RECORDS
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("INCOMPLETE DELIVERY INFORMATION")
print("=" * 65)

incomplete_columns = [
    "order_id",
    "order_status",
    "promised_delivery_date",
    "actual_delivery_date",
    "delivery_delay_days",
    "delivery_info_incomplete"
]

print(
    incomplete_delivery_records[incomplete_columns]
    .head(20)
    .to_string(index=False)
)


# ------------------------------------------------------------
# 12. SAVE OUTPUT FILES
# ------------------------------------------------------------

final_orders_df.to_csv(
    DATA_DIR / "final_orders_df.csv",
    index=False
)

priority_summary.to_csv(
    DATA_DIR / "priority_summary.csv",
    index=False
)

high_priority_cases.to_csv(
    DATA_DIR / "high_priority_cases.csv",
    index=False
)

top_10_high_priority.to_csv(
    DATA_DIR / "top_10_high_priority_cases.csv",
    index=False
)

incomplete_delivery_records.to_csv(
    DATA_DIR / "incomplete_delivery_records.csv",
    index=False
)


# ------------------------------------------------------------
# 13. FINAL VALIDATION
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("FINAL VALIDATION")
print("=" * 65)

print("Total orders:", len(final_orders_df))
print("Unique orders:", final_orders_df["order_id"].nunique())
print("Duplicate orders:", final_orders_df["order_id"].duplicated().sum())

print("\nPriority counts:")
print(final_orders_df["support_priority"].value_counts())

assert final_orders_df["order_id"].is_unique

assert final_orders_df["support_priority"].isin(
    ["High", "Medium", "Low"]
).all()

assert final_orders_df["issue_signal_count"].between(0, 3).all()

print("\nMILESTONE 9 COMPLETED SUCCESSFULLY!")

print("Generated files:")
print("- final_orders_df.csv")
print("- priority_summary.csv")
print("- high_priority_cases.csv")
print("- top_10_high_priority_cases.csv")
print("- incomplete_delivery_records.csv")
