
# =====================================================
# FLIPKART ORDER ISSUE RESOLUTION & CUSTOMER SUPPORT
# MILESTONE 1: ESTABLISH THE ORDER BASELINE
# =====================================================

import pandas as pd
from pathlib import Path

# -----------------------------------------------------
# 1. DEFINE FILE PATH
# -----------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"

ORDERS_FILE = BASE_DIR / "data" / "orders.csv"

# -----------------------------------------------------
# 2. LOAD ORDERS DATASET
# -----------------------------------------------------

orders_df = pd.read_csv(ORDERS_FILE)

print("\n" + "=" * 60)
print("       FLIPKART ORDERS - BASELINE QUALITY REPORT")
print("=" * 60)

# -----------------------------------------------------
# 3. DISPLAY SAMPLE RECORDS
# -----------------------------------------------------

print("\n1. SAMPLE ORDER RECORDS")
print("-" * 60)

print(orders_df.head(5).to_string(index=False))

# -----------------------------------------------------
# 4. RECORD COUNT
# -----------------------------------------------------

total_records = len(orders_df)

# -----------------------------------------------------
# 5. DISTINCT ORDER AND CUSTOMER COUNTS
# -----------------------------------------------------

unique_orders = orders_df["order_id"].nunique()

unique_customers = orders_df["customer_id"].nunique()

# -----------------------------------------------------
# 6. BASELINE SUMMARY
# -----------------------------------------------------

print("\n2. BASELINE SUMMARY")
print("-" * 60)

baseline_summary = pd.DataFrame({
    "Metric": [
        "Total Records",
        "Distinct Orders",
        "Distinct Customers",
        "Total Columns"
    ],
    "Value": [
        total_records,
        unique_orders,
        unique_customers,
        orders_df.shape[1]
    ]
})

print(baseline_summary.to_string(index=False))

# -----------------------------------------------------
# 7. COLUMN DATA TYPES
# -----------------------------------------------------

print("\n3. COLUMN DATA TYPES")
print("-" * 60)

data_types = pd.DataFrame({
    "Column Name": orders_df.columns,
    "Data Type": orders_df.dtypes.astype(str).values
})

print(data_types.to_string(index=False))

# -----------------------------------------------------
# 8. MISSING VALUE REVIEW
# -----------------------------------------------------

print("\n4. MISSING VALUE REVIEW")
print("-" * 60)

missing_review = pd.DataFrame({
    "Column Name": orders_df.columns,
    "Missing Count": orders_df.isnull().sum().values,
    "Missing Percentage": (
        orders_df.isnull().mean().values * 100
    ).round(2)
})

print(missing_review.to_string(index=False))

# -----------------------------------------------------
# 9. TOTAL MISSING VALUES
# -----------------------------------------------------

total_missing = orders_df.isnull().sum().sum()

print("\nTotal Missing Values:", total_missing)

# -----------------------------------------------------
# 10. DATASET STRUCTURE
# -----------------------------------------------------

print("\n5. DATASET STRUCTURE")
print("-" * 60)

print("Rows:", orders_df.shape[0])
print("Columns:", orders_df.shape[1])

print("\nDetailed DataFrame Information:")

orders_df.info()

# -----------------------------------------------------
# 11. FINAL STATUS
# -----------------------------------------------------

print("\n" + "=" * 60)
print("ORDER BASELINE INSPECTION COMPLETED")
print("=" * 60)
