
# ============================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 10: FINAL OPERATIONAL REPORT
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. DEFINE FILE PATHS
# ------------------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"

INPUT_FILE = DATA_DIR / "final_orders_df.csv"

REPORT_FILE = DATA_DIR / "flipkart_order_issue_report.csv"

SUMMARY_FILE = DATA_DIR / "flipkart_issue_summary.xlsx"


# ------------------------------------------------------------
# 2. LOAD FINAL CONSOLIDATED DATASET
# ------------------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        "final_orders_df.csv not found. "
        "Complete Milestone 9 first."
    )

final_orders_df = pd.read_csv(
    INPUT_FILE,
    dtype={"order_id": "string"}
)

print("=" * 70)
print("MILESTONE 10: FINAL OPERATIONAL REPORT")
print("=" * 70)

print("\nFinal dataset shape:", final_orders_df.shape)

print("\nDataset sample:")
print(final_orders_df.head().to_string(index=False))


# ------------------------------------------------------------
# 3. VALIDATE REQUIRED COLUMNS
# ------------------------------------------------------------

required_columns = [
    "order_id",
    "customer_id",
    "customer_city",
    "order_status",
    "delivery_delay_days",
    "refund_count",
    "total_refund_amount",
    "pending_or_failed_refund_count",
    "complaint_count",
    "open_complaint_count",
    "delayed_over_3_days",
    "refund_needs_attention",
    "repeated_complaints",
    "issue_signal_count",
    "support_priority"
]

missing_columns = [
    col for col in required_columns
    if col not in final_orders_df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )


# ------------------------------------------------------------
# 4. CREATE FINAL ORDER-LEVEL REPORT
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("1. CREATING FINAL ORDER-LEVEL REPORT")
print("=" * 70)

report_columns = [
    "order_id",
    "customer_id",
    "customer_city",
    "order_status",
    "delivery_delay_days",
    "refund_count",
    "total_refund_amount",
    "pending_or_failed_refund_count",
    "complaint_count",
    "open_complaint_count",
    "delayed_over_3_days",
    "refund_needs_attention",
    "repeated_complaints",
    "issue_signal_count",
    "support_priority"
]

final_report = final_orders_df[
    report_columns
].copy()


# ------------------------------------------------------------
# 5. SORT ORDERS BY SUPPORT PRIORITY
# ------------------------------------------------------------

priority_order = ["High", "Medium", "Low"]

final_report["support_priority"] = pd.Categorical(
    final_report["support_priority"],
    categories=priority_order,
    ordered=True
)

final_report = final_report.sort_values(
    by=[
        "support_priority",
        "issue_signal_count",
        "delivery_delay_days"
    ],
    ascending=[True, False, False],
    na_position="last"
).reset_index(drop=True)

print("\nFinal report shape:", final_report.shape)

print("\nPriority-sorted order report:")
print(final_report.head(10).to_string(index=False))


# ------------------------------------------------------------
# 6. CREATE PRIORITY SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("2. CREATING PRIORITY SUMMARY")
print("=" * 70)

priority_summary = (
    final_orders_df["support_priority"]
    .value_counts()
    .reindex(priority_order, fill_value=0)
    .rename_axis("support_priority")
    .reset_index(name="order_count")
)

# Calculate percentage of total orders

total_orders = len(final_orders_df)

priority_summary["percentage"] = (
    priority_summary["order_count"]
    / total_orders * 100
).round(2) if total_orders > 0 else 0

print("\nPriority summary:")

print(priority_summary.to_string(index=False))


# ------------------------------------------------------------
# 7. GENERATE KEY BUSINESS METRICS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("3. KEY OPERATIONAL METRICS")
print("=" * 70)

high_count = (
    final_orders_df["support_priority"] == "High"
).sum()

medium_count = (
    final_orders_df["support_priority"] == "Medium"
).sum()

low_count = (
    final_orders_df["support_priority"] == "Low"
).sum()

delayed_count = (
    final_orders_df["delayed_over_3_days"]
    .fillna(False)
    .astype(bool)
    .sum()
)

refund_issue_count = (
    final_orders_df["refund_needs_attention"]
    .fillna(False)
    .astype(bool)
    .sum()
)

repeated_complaint_count = (
    final_orders_df["repeated_complaints"]
    .fillna(False)
    .astype(bool)
    .sum()
)

incomplete_delivery_count = (
    final_orders_df["delivery_info_incomplete"]
    .fillna(False)
    .astype(bool)
    .sum()
    if "delivery_info_incomplete" in final_orders_df.columns
    else 0
)

unresolved_complaint_orders = (
    final_orders_df["open_complaint_count"].fillna(0).gt(0).sum()
)

print("Total orders:", total_orders)
print("High-priority orders:", high_count)
print("Medium-priority orders:", medium_count)
print("Low-priority orders:", low_count)
print("Orders delayed more than 3 days:", delayed_count)
print("Orders with pending/failed refunds:", refund_issue_count)
print("Orders with multiple complaints:", repeated_complaint_count)
print("Orders with open complaints:", unresolved_complaint_orders)
print("Incomplete delivery records:", incomplete_delivery_count)


# ------------------------------------------------------------
# 8. GENERATE THREE TO FIVE BUSINESS FINDINGS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("4. KEY BUSINESS FINDINGS")
print("=" * 70)

high_percentage = (
    high_count / total_orders * 100
    if total_orders > 0 else 0
)

medium_percentage = (
    medium_count / total_orders * 100
    if total_orders > 0 else 0
)

low_percentage = (
    low_count / total_orders * 100
    if total_orders > 0 else 0
)

findings = [
    (
        f"1. Support priority distribution: Out of {total_orders} "
        f"orders, {high_count} ({high_percentage:.2f}%) are High priority, "
        f"{medium_count} ({medium_percentage:.2f}%) are Medium priority, "
        f"and {low_count} ({low_percentage:.2f}%) are Low priority."
    ),

    (
        f"2. Delivery performance: {delayed_count} orders "
        "were delivered more than three days after their promised dates."
    ),

    (
        f"3. Refund management: {refund_issue_count} orders "
        "have at least one pending or failed refund requiring attention."
    ),

    (
        f"4. Customer complaints: {repeated_complaint_count} orders "
        "received multiple complaints, while "
        f"{unresolved_complaint_orders} orders have open complaints."
    ),

    (
        f"5. Data quality: {incomplete_delivery_count} orders "
        "have incomplete delivery-date information and require separate review."
    )
]

for finding in findings:
    print("\n" + finding)


# ------------------------------------------------------------
# 9. EXPORT DETAILED ORDER REPORT
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("5. EXPORTING FINAL REPORT")
print("=" * 70)

final_report.to_csv(
    REPORT_FILE,
    index=False
)

print("Detailed report saved:")
print(REPORT_FILE)


# ------------------------------------------------------------
# 10. EXPORT PRIORITY SUMMARY TO EXCEL
# ------------------------------------------------------------

with pd.ExcelWriter(
    SUMMARY_FILE,
    engine="openpyxl"
) as writer:

    priority_summary.to_excel(
        writer,
        sheet_name="Priority Summary",
        index=False
    )

    # Add business findings as a separate worksheet
    findings_df = pd.DataFrame({
        "Business Findings": findings
    })

    findings_df.to_excel(
        writer,
        sheet_name="Key Findings",
        index=False
    )

print("\nPriority summary saved:")
print(SUMMARY_FILE)


# ------------------------------------------------------------
# 11. FINAL VALIDATION
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("6. FINAL REPORT VALIDATION")
print("=" * 70)

assert len(final_report) == len(final_orders_df)

assert final_report["order_id"].is_unique

assert "order_id" in final_report.columns

assert "support_priority" in final_report.columns

assert "support_priority" in priority_summary.columns

assert "order_count" in priority_summary.columns

assert priority_summary["order_count"].sum() == total_orders

assert REPORT_FILE.exists()

assert SUMMARY_FILE.exists()

print("Total orders in final report:", len(final_report))

print("Total orders in priority summary:",
      priority_summary["order_count"].sum())

print("Number of business findings:", len(findings))

print("\nAll validation checks passed!")

print("\n" + "=" * 70)
print("MILESTONE 10 COMPLETED SUCCESSFULLY")
print("=" * 70)

print("\nGenerated files:")
print("- flipkart_order_issue_report.csv")
print("- flipkart_issue_summary.xlsx")
