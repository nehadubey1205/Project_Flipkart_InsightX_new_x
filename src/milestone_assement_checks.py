
import pandas as pd
from pathlib import Path


# Project paths
BASE_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")

DATA_DIR = BASE_DIR / "data"

# Load source datasets
orders_df = pd.read_csv(DATA_DIR / "orders.csv")
refunds_df = pd.read_excel(DATA_DIR / "refunds.xlsx")
complaints_df = pd.read_json(DATA_DIR / "customer_complaints.json")

# Load cleaned datasets
orders_clean = pd.read_csv(
    DATA_DIR / "orders_clean.csv",
    parse_dates=[
        "order_date",
        "promised_delivery_date",
        "actual_delivery_date"
    ]
)

refunds_clean = pd.read_csv(
    DATA_DIR / "refunds_clean.csv",
    parse_dates=["refund_date"]
)

complaints_clean = pd.read_csv(
    DATA_DIR / "complaints_clean.csv",
    parse_dates=["complaint_date"]
)

# Load aggregated datasets
city_delay_summary = pd.read_csv(
    DATA_DIR / "city_delay_summary.csv"
)

refunds_by_order = pd.read_csv(
    DATA_DIR / "refunds_by_order.csv"
)

orders_refunds_df = pd.read_csv(
    DATA_DIR / "orders_refunds_df.csv"
)

complaints_by_order = pd.read_csv(
    DATA_DIR / "complaints_by_order.csv"
)

# Load final consolidated dataset
final_orders_df = pd.read_csv(
    DATA_DIR / "final_orders_df.csv"
)

# Load final reports
final_report = pd.read_csv(
    DATA_DIR / "flipkart_order_issue_report.csv"
)

priority_summary = pd.read_excel(
    DATA_DIR / "flipkart_issue_summary.xlsx",
    sheet_name="Priority Summary"
)

print(final_report)
print("All available milestone datasets loaded successfully.")
