import pandas as pd

from core.model_loader import get_model
from core.feature_schema import (
    FEATURE_NAMES,
    validate_feature_schema
)


def predict_phishing(features):

    # Validate all 30 features
    validate_feature_schema(features)

    # Validate feature values
    for name in FEATURE_NAMES:

        value = features[name]

        if value not in (-1, 0, 1):
            raise ValueError(
                f"Invalid value for {name}: {value}. "
                "Expected -1, 0, or 1."
            )

    # Maintain the original training feature order
    input_data = pd.DataFrame(
        [[features[name] for name in FEATURE_NAMES]],
        columns=FEATURE_NAMES
    )

    # Load trained model
    model = get_model()

    # Generate prediction
    prediction = int(model.predict(input_data)[0])

    probabilities = model.predict_proba(input_data)[0]

    # Identify the probability corresponding to class 1
    phishing_index = list(model.classes_).index(1)

    phishing_probability = float(
        probabilities[phishing_index]
    )

    legitimate_probability = 1 - phishing_probability

    if prediction == 1:
        classification = "Phishing Website"
    else:
        classification = "Legitimate Website"

    return {
        "prediction": prediction,
        "classification": classification,
        "phishing_probability": round(
            phishing_probability * 100, 2
        ),
        "legitimate_probability": round(
            legitimate_probability * 100, 2
        ),
        "model": "XGBoost"
    }