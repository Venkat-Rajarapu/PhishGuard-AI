import pandas as pd

from core.feature_extractor import extract_url_features
from core.feature_schema import FEATURE_NAMES
from core.url_model_loader import load_url_model


# Exact feature order used during URL-only training.
URL_FEATURE_NAMES = [
    "having_IP_Address",
    "URL_Length",
    "Shortining_Service",
    "having_At_Symbol",
    "double_slash_redirecting",
    "Prefix_Suffix",
    "having_Sub_Domain",
    "HTTPS_token",
]


def calculate_risk_level(score):

    if score < 30:
        return "Low"

    elif score < 60:
        return "Moderate"

    elif score < 85:
        return "High"

    return "Critical"


def predict_url(url):

    # Step 1: Extract URL features.
    extraction = extract_url_features(url)

    features = extraction["features"]

    # Step 2: Ensure all eight required features exist.
    missing = [
        name for name in URL_FEATURE_NAMES
        if features.get(name) is None
    ]

    if missing:
        raise ValueError(
            f"Missing URL features: {missing}"
        )

    # Step 3: Arrange features in training order.
    input_data = pd.DataFrame(
        [[features[name] for name in URL_FEATURE_NAMES]],
        columns=URL_FEATURE_NAMES
    )

    # Step 4: Load URL-only model.
    model = load_url_model()

    # Step 5: Predict probabilities.
    probabilities = model.predict_proba(input_data)[0]

    classes = list(model.classes_)

    if 1 not in classes or 0 not in classes:
        raise ValueError(
            "Model must contain classes 0 (legitimate) "
            "and 1 (phishing)."
        )

    phishing_probability = float(
        probabilities[classes.index(1)]
    )

    legitimate_probability = float(
        probabilities[classes.index(0)]
    )

    # Step 6: Classification.
    prediction = (
        "Phishing"
        if phishing_probability >= 0.5
        else "Legitimate"
    )

    # Step 7: Risk score.
    risk_score = phishing_probability * 100

    risk_level = calculate_risk_level(risk_score)

    # Step 8: Return structured results.
    return {
        "url": url,
        "classification": prediction,
        "phishing_probability": round(
            risk_score, 2
        ),
        "legitimate_probability": round(
            legitimate_probability * 100, 2
        ),
        "risk_score": round(risk_score, 2),
        "risk_level": risk_level,
        "model_name": "XGBoost URL-Only",
        "extracted_features": {
            name: features[name]
            for name in URL_FEATURE_NAMES
        },
        "unavailable_features": extraction[
            "unavailable_features"
        ],
        "extracted_feature_count": extraction[
            "extracted_count"
        ],
        "total_feature_count": extraction[
            "total_features"
        ],
        "prediction_note": (
            "Experimental URL-only prediction. "
            "This score is not a calibrated probability "
            "or a guarantee of website safety."
        )
    }