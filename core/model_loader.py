import joblib
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = PROJECT_ROOT / "models" / "xgboost.joblib"

_model = None


def load_model():

    global _model

    if _model is not None:
        return _model

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    _model = joblib.load(MODEL_PATH)

    if not hasattr(_model, "predict"):
        raise TypeError("Loaded object is not a valid ML model.")

    if getattr(_model, "n_features_in_", None) != 30:
        raise ValueError(
            "Model does not match the expected 30-feature schema."
        )

    print("XGBoost model loaded successfully!")

    return _model


def get_model():

    return load_model()