
from pathlib import Path
import joblib
import pandas as pd

from sids.data import feature_frame


# Location of the saved model
MODEL_PATH = Path("models") / "intrusion_model.joblib"


# Load the trained model
def load_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Trained model not found. Please train the model first."
        )

    model = joblib.load(MODEL_PATH)

    return model


# Predict network activity
def predict_flow(model, flow_data):

    # Convert input into a DataFrame
    frame = pd.DataFrame([flow_data])

    # Extract the required 39 features
    features = feature_frame(frame)

    # Make prediction
    prediction = model.predict(features)[0]

    # Get prediction probabilities
    probabilities = model.predict_proba(features)[0]

    # Get class names
    classes = model.classes_

    # Create probability information
    confidence = {
        class_name: float(probability)
        for class_name, probability in zip(classes, probabilities)
    }

    return {
        "prediction": str(prediction),
        "confidence": confidence
    }
