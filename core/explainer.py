def generate_explanation(prediction_result, risk_result):
    
    classification = prediction_result["classification"]

    phishing_probability = prediction_result[
        "phishing_probability"
    ]

    risk_level = risk_result["risk_level"]

    if classification == "Phishing Website":

        summary = (
            "The machine learning model identified characteristics "
            "associated with phishing websites."
        )

        safety_advice = [
            "Avoid entering passwords or personal information.",
            "Do not provide banking or payment details.",
            "Avoid downloading files from this website.",
            "Verify the website through its official domain."
        ]

    else:

        summary = (
            "The machine learning model identified characteristics "
            "more consistent with legitimate websites."
        )

        safety_advice = [
            "Check the website domain carefully.",
            "Avoid sharing sensitive information unnecessarily.",
            "Verify the website before making payments."
        ]

    if risk_level == "Critical":

        conclusion = (
            "Critical risk detected. Avoid interacting with this website."
        )

    elif risk_level == "High":

        conclusion = (
            "High risk detected. Do not enter sensitive information."
        )

    elif risk_level == "Moderate":

        conclusion = (
            "Moderate risk detected. Additional verification is recommended."
        )

    else:

        conclusion = (
            "Low risk detected. Continue to exercise normal caution."
        )

    return {
        "classification": classification,
        "phishing_probability": phishing_probability,
        "risk_level": risk_level,
        "summary": summary,
        "conclusion": conclusion,
        "safety_advice": safety_advice,
        "disclaimer": (
            "This is an automated machine learning assessment, "
            "not a guarantee that a website is safe or malicious."
        )
    }