## Milestone 2 · Onboard finance and customer support data
# **From the team:** The finance team exports refunds to a spreadsheet, while customer support maintains a JSON complaint log. The team wants assurance that both files can be used alongside the orders data.

# **Your responsibility:** Load and inspect both sources, assess their shapes and fields, and describe the current distribution of refund outcomes and complaint types. Identify any data quality concerns worth revisiting during cleaning.

# **Handover evidence:** Keep raw DataFrames as **`refunds_df`** and **`complaints_df`**. Present counts and readable category/status summaries.

# =====================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 2: FINANCE & CUSTOMER SUPPORT DATA
# =====================================================

# =====================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 2: FINANCE & CUSTOMER SUPPORT DATA
# =====================================================

import pandas as pd
from pathlib import Path

# -----------------------------------------------------
# 1. DEFINE FILE PATHS
# -----------------------------------------------------

#C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project\src\refunds.xlsx\customer_complaints.json
BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")
#C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project\src\refunds.xlsx\customer_complaints.json
DATA_DIR = BASE_DIR / "data"
REFUNDS_FILE = DATA_DIR / "refunds.xlsx"


COMPLAINTS_FILE = DATA_DIR / "customer_complaints.json"
ORDERS_FILE = DATA_DIR / "orders.csv"

print(f"Project directory: {BASE_DIR}")
print(f"Data directory: {DATA_DIR}")

print(f"Orders file: {ORDERS_FILE}")
print(f"Refunds file: {REFUNDS_FILE}")
print(f"Complaints file: {COMPLAINTS_FILE}")

# # -----------------------------------------------------
# # 2. CHECK FILE AVAILABILITY
# # -----------------------------------------------------

required_files = [REFUNDS_FILE, COMPLAINTS_FILE]

for file in required_files:
    if not file.exists():
        raise FileNotFoundError(f"File not found: {file}")

print("Both source files are available!")

# -----------------------------------------------------
# 3. LOAD REFUNDS DATASET
# -----------------------------------------------------

refunds_df = pd.read_excel(REFUNDS_FILE)

print("\nRefunds dataset loaded successfully!")

# -----------------------------------------------------
# 4. LOAD CUSTOMER COMPLAINTS DATASET
# -----------------------------------------------------

complaints_df = pd.read_json(COMPLAINTS_FILE)

print("Customer complaints dataset loaded successfully!")

# =====================================================
# 5. REFUNDS DATASET INSPECTION
# =====================================================

print("\n" + "=" * 60)
print("              REFUNDS DATA INSPECTION")
print("=" * 60)

# Display first five records

print("\n1. SAMPLE REFUND RECORDS")

print(refunds_df.head(5).to_string(index=False))


# Check dataset dimensions

print("\n2. REFUNDS DATASET SHAPE")

print("Total Records:", refunds_df.shape[0])

print("Total Columns:", refunds_df.shape[1])


# Display column names

print("\n3. REFUNDS COLUMN NAMES")

print(refunds_df.columns.tolist())


# Display data types

print("\n4. REFUNDS DATA TYPES")

print(refunds_df.dtypes)


# Detailed information

print("\n5. REFUNDS DATASET INFORMATION")

refunds_df.info()


# Check missing values

print("\n6. REFUNDS MISSING VALUE REVIEW")

refunds_missing = pd.DataFrame({
    "Column": refunds_df.columns,
    "Missing Count": refunds_df.isnull().sum().values,
    "Missing Percentage": (
        refunds_df.isnull().mean().values * 100
    ).round(2)
})

print(refunds_missing.to_string(index=False))


# Count distinct refund IDs and associated orders

print("\n7. REFUND RECORD COUNTS")

print(
    "Distinct Refund IDs:",
    refunds_df["refund_id"].nunique()
)

print(
    "Distinct Orders:",
    refunds_df["order_id"].nunique()
)

# =====================================================
# 7. CUSTOMER COMPLAINTS DATASET INSPECTION
# =====================================================

print("\n" + "=" * 60)
print("         CUSTOMER COMPLAINTS DATA INSPECTION")
print("=" * 60)

# Display first five records

print("\n1. SAMPLE COMPLAINT RECORDS")

print(complaints_df.head(5).to_string(index=False))


# Check dataset dimensions

print("\n2. COMPLAINT DATASET SHAPE")

print("Total Records:", complaints_df.shape[0])

print("Total Columns:", complaints_df.shape[1])


# Display column names

print("\n3. COMPLAINT COLUMN NAMES")

print(complaints_df.columns.tolist())


# Display data types

print("\n4. COMPLAINT DATA TYPES")

print(complaints_df.dtypes)


# Detailed information

print("\n5. COMPLAINT DATASET INFORMATION")

complaints_df.info()


# Check missing values

print("\n6. COMPLAINT MISSING VALUE REVIEW")

complaints_missing = pd.DataFrame({
    "Column": complaints_df.columns,
    "Missing Count": complaints_df.isnull().sum().values,
    "Missing Percentage": (
        complaints_df.isnull().mean().values * 100
    ).round(2)
})

print(complaints_missing.to_string(index=False))


# Count unique complaint IDs and associated orders

print("\n7. COMPLAINT RECORD COUNTS")

print(
    "Distinct Complaint IDs:",
    complaints_df["complaint_id"].nunique()
)

print(
    "Distinct Orders:",
    complaints_df["order_id"].nunique()
)

print(
    "Distinct Customers:",
    complaints_df["customer_id"].nunique()
)


# =====================================================
# 8. COMPLAINT TYPE DISTRIBUTION
# =====================================================

print("\n" + "=" * 60)
print("             COMPLAINT TYPE DISTRIBUTION")
print("=" * 60)

complaint_type_summary = (
    complaints_df["complaint_type"]
    .value_counts(dropna=False)
    .reset_index()
)

complaint_type_summary.columns = [
    "Complaint Type",
    "Number of Complaints"
]

complaint_type_summary["Percentage"] = (
    complaint_type_summary["Number of Complaints"]
    / len(complaints_df) * 100
).round(2)

print(complaint_type_summary.to_string(index=False))
print(f"Project directory: {BASE_DIR}")
print(f"Data directory: {DATA_DIR}")

print(f"Orders file: {ORDERS_FILE}")
print(f"Refunds file: {REFUNDS_FILE}")
print(f"Complaints file: {COMPLAINTS_FILE}")
print(f"Project directory: {BASE_DIR}")
print(f"Data directory: {DATA_DIR}")

print(f"Orders file: {ORDERS_FILE}")
print(f"Refunds file: {REFUNDS_FILE}")
print(f"Complaints file: {COMPLAINTS_FILE}")
