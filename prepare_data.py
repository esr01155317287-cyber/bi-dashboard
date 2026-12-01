"""Cleans the raw Kaggle 'Sample - Superstore.csv' and writes data/superstore.csv.
Source: https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
Usage: python prepare_data.py "path/to/Sample - Superstore.csv"
"""
import sys
import pandas as pd

raw = sys.argv[1] if len(sys.argv) > 1 else "Sample - Superstore.csv"
df = pd.read_csv(raw, encoding="latin-1")
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
keep = ["Order ID", "Order Date", "Ship Mode", "Segment", "State", "Region", "Category",
        "Sub-Category", "Product Name", "Sales", "Quantity", "Discount", "Profit"]
df = df[keep].drop_duplicates().dropna().sort_values("Order Date")
df.to_csv("data/superstore.csv", index=False, encoding="utf-8")
print(df.shape, df["Order Date"].min().date(), "->", df["Order Date"].max().date())
