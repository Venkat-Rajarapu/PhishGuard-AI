from pathlib import Path
from functools import lru_cache

import joblib


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "xgboost_url_only.joblib"

EXPECTED_FEATURE_COUNT = 8


@lru_cache(maxsize=1)
def load_url_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"URL-only model not found: {MODEL_PATH}"
        )

    model = joblib.load(MODEL_PATH)

    if not hasattr(model, "n_features_in_"):
        raise ValueError(
            "Loaded model does not expose its feature count."
        )

    if model.n_features_in_ != EXPECTED_FEATURE_COUNT:
        raise ValueError(
            f"Expected {EXPECTED_FEATURE_COUNT} features, "
            f"but model expects {model.n_features_in_}."
        )

    return model
