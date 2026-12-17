
# ============================================================
# FLIPKART ORDER ISSUE RESOLUTION PROJECT
# MILESTONE 5: MEASURE DELIVERY RELIABILITY
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. DEFINE FILE PATHS
# ------------------------------------------------------------

BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"
#REFUNDS_FILE = DATA_DIR / "refunds.xlsx"

ORDERS_CLEAN_FILE = DATA_DIR / "orders_clean.csv"

if not ORDERS_CLEAN_FILE.exists():
    raise FileNotFoundError(
        "orders_clean.csv not found. Complete Milestone 3 first."
    )

# ------------------------------------------------------------
# 2. LOAD CLEANED ORDERS DATA
# ------------------------------------------------------------

orders_clean = pd.read_csv(ORDERS_CLEAN_FILE)

print("=" * 70)
print("MILESTONE 5: DELIVERY RELIABILITY ANALYSIS")
print("=" * 70)

print("\nOriginal cleaned dataset shape:", orders_clean.shape)

# ------------------------------------------------------------
# 3. VALIDATE REQUIRED COLUMNS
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
    if col not in orders_clean.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# ------------------------------------------------------------
# 4. ENSURE CORRECT DATA TYPES
# ------------------------------------------------------------

date_columns = [
    "order_date",
    "promised_delivery_date",
    "actual_delivery_date"
]

for col in date_columns:
    orders_clean[col] = pd.to_datetime(
        orders_clean[col],
        errors="coerce"
    )

orders_clean["order_amount"] = pd.to_numeric(
    orders_clean["order_amount"],
    errors="coerce"
)

orders_clean["order_status"] = (
    orders_clean["order_status"]
    .astype("string")
    .str.strip()
    .str.casefold()
)

# ------------------------------------------------------------
# 5. ORDER VOLUME BY STATUS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("1. ORDER VOLUME BY STATUS")
print("=" * 70)

order_status_summary = (
    orders_clean["order_status"]
    .value_counts(dropna=False)
    .rename_axis("order_status")
    .reset_index(name="order_count")
)

order_status_summary["percentage"] = (
    order_status_summary["order_count"]
    / len(orders_clean) * 100
).round(2)

print(order_status_summary.to_string(index=False))

# ------------------------------------------------------------
# 6. REVENUE BY PRODUCT CATEGORY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("2. REVENUE BY PRODUCT CATEGORY")
print("=" * 70)

category_revenue_summary = (
    orders_clean
    .groupby("product_category", dropna=False)
    .agg(
        total_orders=("order_id", "nunique"),
        total_revenue=("order_amount", "sum"),
        average_order_value=("order_amount", "mean")
    )
    .reset_index()
    .sort_values(
        by="total_revenue",
        ascending=False,
        na_position="last"
    )
)

category_revenue_summary["total_revenue"] = (
    category_revenue_summary["total_revenue"].round(2)
)

category_revenue_summary["average_order_value"] = (
    category_revenue_summary["average_order_value"].round(2)
)

print(category_revenue_summary.to_string(index=False))

# ------------------------------------------------------------
# 7. CALCULATE DELIVERY DELAY DAYS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("3. DELIVERY DELAY CALCULATION")
print("=" * 70)

# Only Delivered orders with both dates available
valid_delivery_mask = (
    orders_clean["order_status"].eq("delivered")
    & orders_clean["promised_delivery_date"].notna()
    & orders_clean["actual_delivery_date"].notna()
)

# Initialize as missing for all orders
orders_clean["delivery_delay_days"] = pd.Series(
    pd.NA,
    index=orders_clean.index,
    dtype="Int64"
)

# Calculate calendar-day difference only for valid deliveries
orders_clean.loc[
    valid_delivery_mask,
    "delivery_delay_days"
] = (
    orders_clean.loc[
        valid_delivery_mask,
        "actual_delivery_date"
    ]
    - orders_clean.loc[
        valid_delivery_mask,
        "promised_delivery_date"
    ]
).dt.days.astype("Int64")

print("Valid completed deliveries:", valid_delivery_mask.sum())

print(
    "Orders without a computable delivery delay:",
    orders_clean["delivery_delay_days"].isna().sum()
)

# ------------------------------------------------------------
# 8. CLASSIFY DELIVERY PERFORMANCE
# ------------------------------------------------------------

orders_clean["delivery_performance"] = pd.Series(
    "Not Computable",
    index=orders_clean.index,
    dtype="string"
)

orders_clean.loc[
    valid_delivery_mask
    & orders_clean["delivery_delay_days"].gt(0),
    "delivery_performance"
] = "Delayed"

orders_clean.loc[
    valid_delivery_mask
    & orders_clean["delivery_delay_days"].eq(0),
    "delivery_performance"
] = "On Time"

orders_clean.loc[
    valid_delivery_mask
    & orders_clean["delivery_delay_days"].lt(0),
    "delivery_performance"
] = "Early"

print("\nDELIVERY PERFORMANCE DISTRIBUTION")

delivery_performance_summary = (
    orders_clean["delivery_performance"]
    .value_counts(dropna=False)
    .rename_axis("delivery_performance")
    .reset_index(name="order_count")
)

print(delivery_performance_summary.to_string(index=False))

# ------------------------------------------------------------
# 9. DELIVERY DELAY STATISTICS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("4. DELIVERY DELAY STATISTICS")
print("=" * 70)

computed_delays = orders_clean.loc[
    valid_delivery_mask,
    "delivery_delay_days"
]

if not computed_delays.empty:

    print("Average delay (days):", round(computed_delays.mean(), 2))

    print("Maximum delay (days):", computed_delays.max())

    print("Minimum delay (days):", computed_delays.min())

    print(
        "Delayed orders:",
        computed_delays.gt(0).sum()
    )

    print(
        "On-time orders:",
        computed_delays.eq(0).sum()
    )

    print(
        "Early orders:",
        computed_delays.lt(0).sum()
    )

else:
    print("No completed deliveries with valid dates were found.")

# ------------------------------------------------------------
# 10. CITY-WISE DELAY ANALYSIS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("5. CITY-WISE DELAY ANALYSIS")
print("=" * 70)

# Only completed deliveries with positive delay
delayed_orders = orders_clean.loc[
    valid_delivery_mask
    & orders_clean["delivery_delay_days"].gt(0)
].copy()

# Count delayed orders by city
city_delay_summary = (
    delayed_orders
    .groupby("customer_city", dropna=False)
    .agg(
        delayed_order_count=("order_id", "nunique")
    )
    .reset_index()
    .sort_values(
        by="delayed_order_count",
        ascending=False
    )
)

print("\nCOMPLETE CITY DELAY SUMMARY")

print(city_delay_summary.to_string(index=False))

# ------------------------------------------------------------
# 11. TOP FIVE CITIES WITH MOST DELAYS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("6. TOP FIVE CITIES WITH MOST DELAYED ORDERS")
print("=" * 70)

top_5_cities = city_delay_summary.head(5)

print(top_5_cities.to_string(index=False))

# ------------------------------------------------------------
# 12. FINAL CLEAN DATASET REVIEW
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("7. UPDATED ORDERS CLEAN DATASET")
print("=" * 70)

print(orders_clean.head(10).to_string(index=False))

print("\nFinal dataset shape:", orders_clean.shape)

print("\nNew delivery_delay_days column:")
print(orders_clean["delivery_delay_days"].describe())

# ------------------------------------------------------------
# 13. SAVE UPDATED DATASETS
# ------------------------------------------------------------

orders_clean.to_csv(
    ORDERS_CLEAN_FILE,
    index=False
)

city_delay_summary.to_csv(
    DATA_DIR / "city_delay_summary.csv",
    index=False
)

order_status_summary.to_csv(
    DATA_DIR / "order_status_summary.csv",
    index=False
)

category_revenue_summary.to_csv(
    DATA_DIR / "category_revenue_summary.csv",
    index=False
)

delivery_performance_summary.to_csv(
    DATA_DIR / "delivery_performance_summary.csv",
    index=False
)

print("\n" + "=" * 70)
print("MILESTONE 5 COMPLETED SUCCESSFULLY")
print("=" * 70)

print("Updated: orders_clean.csv")
print("Created: city_delay_summary.csv")
print("Created: order_status_summary.csv")
print("Created: category_revenue_summary.csv")
print("Created: delivery_performance_summary.csv")

# ------------------------------------------------------------
# 10. CITY-WISE DELAY ANALYSIS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("5. CITY-WISE DELAY ANALYSIS")
print("=" * 70)

# Create a temporary indicator for delayed deliveries
orders_clean["_is_delayed"] = (
    valid_delivery_mask
    & orders_clean["delivery_delay_days"].gt(0)
).fillna(False)

# Include all cities, even those with zero delayed orders
city_delay_summary = (
    orders_clean
    .groupby("customer_city", dropna=False)
    .agg(
        delayed_order_count=("_is_delayed", "sum")
    )
    .reset_index()
    .sort_values(
        by="delayed_order_count",
        ascending=False
    )
)

# Remove temporary calculation column
orders_clean.drop(
    columns=["_is_delayed"],
    inplace=True
)

print("\nCOMPLETE CITY DELAY SUMMARY")

print(city_delay_summary.to_string(index=False))

# ------------------------------------------------------------
# 11. TOP FIVE CITIES
# ------------------------------------------------------------

print("\nTOP FIVE CITIES WITH MOST DELAYS")

top_5_cities = city_delay_summary.head(5)

print(top_5_cities.to_string(index=False))
