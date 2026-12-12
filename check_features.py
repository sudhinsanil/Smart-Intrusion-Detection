
from pathlib import Path
import pandas as pd

from sids.data import feature_frame, target_series


# Dataset location
DATASET_PATH = (
    Path("data") /
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv"
)


# Read dataset
df = pd.read_csv(
    DATASET_PATH,
    low_memory=False
)


# Prepare features and labels
X = feature_frame(df)
y = target_series(df)


# Display results
print("Original dataset shape:", df.shape)

print("Feature dataset shape:", X.shape)

print("Label dataset shape:", y.shape)

print("\nSelected features:")
print(list(X.columns))

print("\nLabel distribution:")
print(y.value_counts(dropna=False))

print("\nMissing values:")
print(X.isna().sum().sum())
