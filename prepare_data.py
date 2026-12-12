
from pathlib import Path
import pandas as pd
import joblib
import json

from sklearn.model_selection import train_test_split

from sids.data import LIVE_FEATURES, normalize_column, feature_frame, target_series


from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report
)

from sids.model import create_model

# 1. Dataset location
DATASET_PATH = (
    Path("data") /
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv"
)



# 2. Read only the required columns
required_columns = set(LIVE_FEATURES) | {"label"}

df = pd.read_csv(
    DATASET_PATH,
    usecols=lambda column: normalize_column(column) in required_columns,
    low_memory=False
)

print("Dataset loaded:", df.shape)


# 3. Extract features and labels
X = feature_frame(df)
y = target_series(df)


# 4. Keep only BENIGN and PortScan records
valid_labels = ["BENIGN", "PortScan"]

valid_rows = y.isin(valid_labels)

X = X.loc[valid_rows]
y = y.loc[valid_rows]

print("\nRecords after selecting labels:", len(X))
print("\nOriginal class distribution:")
print(y.value_counts())


# 5. Combine features and labels
data = X.copy()
data["label"] = y


# 6. Select a sample of 100,000 rows
sample_size = min(100000, len(data))

data = data.sample(
    n=sample_size,
    random_state=42
)

print("\nSampled records:", len(data))


# 7. Remove exact duplicate records
before_duplicates = len(data)

data = data.drop_duplicates(
    subset=LIVE_FEATURES + ["label"]
)

duplicates_removed = before_duplicates - len(data)

print("Duplicate records removed:", duplicates_removed)
print("Records after duplicate removal:", len(data))


# 8. Separate features and labels again
X = data[LIVE_FEATURES]
y = data["label"]


# 9. Split into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# 10. Display the results
print("\n---------- FINAL DATASET DETAILS ----------")

print("Training features:", X_train.shape)
print("Testing features:", X_test.shape)

print("Training labels:", y_train.shape)
print("Testing labels:", y_test.shape)

print("\nTraining class distribution:")
print(y_train.value_counts())

print("\nTesting class distribution:")
print(y_test.value_counts())

print("\nData preparation completed successfully!")

# 11. Create the machine-learning pipeline
model = create_model()


# 12. Train the model
print("\nTraining Random Forest model...")

model.fit(X_train, y_train)

print("Model training completed!")


# 13. Predict the testing records
y_pred = model.predict(X_test)


# 14. Evaluate the model
accuracy = accuracy_score(y_test, y_pred)

print("\n---------- MODEL EVALUATION ----------")

print("Accuracy:", accuracy)

print("\nConfusion Matrix:")

print(confusion_matrix(
    y_test,
    y_pred,
    labels=["BENIGN", "PortScan"]
))

print("\nClassification Report:")

print(classification_report(
    y_test,
    y_pred,
    labels=["BENIGN", "PortScan"]
))


# 15. Save the trained model
MODEL_PATH = Path("models") / "intrusion_model.joblib"

joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully at:", MODEL_PATH)


# 16. Save model metadata

metadata = {
    "model_name": "Random Forest",
    "number_of_trees": 160,
    "features": LIVE_FEATURES,
    "number_of_features": len(LIVE_FEATURES),
    "classes": ["BENIGN", "PortScan"],
    "accuracy": float(accuracy),
    "training_records": int(len(X_train)),
    "testing_records": int(len(X_test)),
    "confusion_matrix": confusion_matrix(
        y_test,
        y_pred,
        labels=["BENIGN", "PortScan"]
    ).tolist()
}

METADATA_PATH = Path("models") / "model_metadata.json"

with open(METADATA_PATH, "w") as file:
    json.dump(metadata, file, indent=4)

print("Model metadata saved successfully!")

