from pathlib import Path
import pandas as pd

DATA_DIR = Path(r"C:\Users\Neha\Downloads\data_engineer\almabetter\Project_python\Flipkart_Project")
REQUIRED_FILES = ["orders.csv", "refunds.xlsx", "customer_complaints.json"]

missing = [name for name in REQUIRED_FILES if not (DATA_DIR / name).is_file()]
if missing:
    raise FileNotFoundError(
        f"Missing files: {missing}\n"
        f"Place them in: {DATA_DIR}"
    )

print("All 3 source files are available.")