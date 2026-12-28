from pathlib import Path
import pandas as pd

# Get the folder containing main.py
DATA_DIR = Path(__file__).resolve().parent

# Required files
REQUIRED_FILES = [
    "orders.csv",
    "refunds.xlsx",
    "customer_complaints.json"
]

# Check missing files
missing = [
    name for name in REQUIRED_FILES
    if not (DATA_DIR / name).exists()
]

if missing:
    raise FileNotFoundError(
        f"Missing files: {missing}"
    )

print("All 3 source files are available!")

# Load datasets

orders_df = pd.read_csv(DATA_DIR / "orders.csv")

refunds_df = pd.read_excel(DATA_DIR / "refunds.xlsx")

complaints_df = pd.read_json(
    DATA_DIR / "customer_complaints.json"
)

# Display records

print("\nORDERS DATA")
print(orders_df.head())

print("\nREFUNDS DATA")
print(refunds_df.head())

print("\nCUSTOMER COMPLAINTS DATA")
print(complaints_df.head())
