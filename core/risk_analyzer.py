def analyze_risk(phishing_probability):
    
    if not isinstance(phishing_probability, (int, float)):
        raise TypeError("Probability must be numeric.")

    if not 0 <= phishing_probability <= 100:
        raise ValueError("Probability must be between 0 and 100.")

    if phishing_probability < 30:
        risk_level = "Low"
        recommendation = "No strong phishing indicators were identified."

    elif phishing_probability < 60:
        risk_level = "Moderate"
        recommendation = "Exercise caution before interacting with this website."

    elif phishing_probability < 85:
        risk_level = "High"
        recommendation = "Avoid entering sensitive information."

    else:
        risk_level = "Critical"
        recommendation = "Do not visit or interact with this website."

    return {
        "phishing_probability": round(phishing_probability, 2),
        "risk_level": risk_level,
        "recommendation": recommendation
    }