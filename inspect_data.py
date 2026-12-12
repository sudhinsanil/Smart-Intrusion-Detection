
from pathlib import Path
import pandas as pd


# Dataset location
DATASET_PATH = (
    Path("data") /
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv"
)


# Read the CSV file
df = pd.read_csv(DATASET_PATH, low_memory=False)


# Display dataset information
print("Dataset loaded successfully!")

print("\nDataset shape:")
print(df.shape)


# Display column names
print("\nColumn names:")

for column in df.columns:
    print(column)


# Display first five records
print("\nFirst five records:")
print(df.head())


# Find the label column
label_column = next(
    (column for column in df.columns
     if column.strip().lower() == "label"),
    None
)


# Display class distribution
if label_column is not None:
    print("\nLabel distribution:")
    print(df[label_column].value_counts(dropna=False))
else:
    print("Label column not found!")
