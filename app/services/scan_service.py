

from core.url_validator import validate_url
from core.url_predictor import predict_url

from app.database.scan_repository import save_scan


def scan_url(url):

    # 1. Validate URL
    validation = validate_url(url)

    if not validation["valid"]:
        return {
            "success": False,
            "error": validation["message"]
        }, 400

    normalized_url = validation["url"]

    # 2. Generate prediction
    result = predict_url(normalized_url)

    # 3. Generate explanation
    explanation = (
        f"The URL was classified as {result['classification']}. "
        f"Phishing score: {result['phishing_probability']}%. "
        f"Risk level: {result['risk_level']}. "
        f"Prediction generated using the URL-only XGBoost model."
    )

    # 4. Prepare database record
    scan_data = {
        "url": normalized_url,
        "classification": result["classification"],
        "prediction": (
            1 if result["classification"] == "Phishing" else 0
        ),
        "phishing_probability": result["phishing_probability"],
        "legitimate_probability": result["legitimate_probability"],
        "risk_level": result["risk_level"],
        "model_name": result["model_name"],
        "explanation": explanation
    }

    # 5. Save scan history
    scan_id = save_scan(scan_data)

    # 6. Prepare API response
    result["success"] = True
    result["scan_id"] = scan_id
    result["explanation"] = explanation

    result["validation"] = {
        "valid": True,
        "hostname": validation["hostname"],
        "scheme": validation["scheme"]
    }

    return result, 200