
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline


def create_model():

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),

        ("scaler", StandardScaler()),

        ("classifier", RandomForestClassifier(
            n_estimators=160,
            random_state=42,
            n_jobs=-1
        ))
    ])

    return model
