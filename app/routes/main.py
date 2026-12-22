from flask import Blueprint, jsonify, render_template
from app.database.db import get_db
from app.database.scan_repository import get_all_scans

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def home():
    db = get_db()
    total_scans = db.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
    phishing_count = db.execute("SELECT COUNT(*) FROM scans WHERE classification = 'Phishing'").fetchone()[0]
    legitimate_count = db.execute("SELECT COUNT(*) FROM scans WHERE classification = 'Legitimate'").fetchone()[0]

    return render_template(
        "dashboard.html",
        total_scans=total_scans,
        phishing_count=phishing_count,
        legitimate_count=legitimate_count,
        recent_scans=get_all_scans(limit=5)
    )

@main_bp.route("/api/health")
def health():
    return jsonify({
        "success": True,
        "status": "healthy",
        "service": "phishing-detection-api"
    })

@main_bp.route("/api/dashboard/stats")
def dashboard_stats():
    db = get_db()

    total = db.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
    phishing = db.execute("SELECT COUNT(*) FROM scans WHERE classification = 'Phishing'").fetchone()[0]
    legitimate = db.execute("SELECT COUNT(*) FROM scans WHERE classification = 'Legitimate'").fetchone()[0]

    risk_rows = db.execute(
        "SELECT risk_level, COUNT(*) AS count FROM scans GROUP BY risk_level"
    ).fetchall()

    risk_distribution = {
        "Low": 0,
        "Moderate": 0,
        "High": 0,
        "Critical": 0
    }

    for row in risk_rows:
        if row["risk_level"] in risk_distribution:
            risk_distribution[row["risk_level"]] = row["count"]

    detection_rate = round(phishing / total * 100, 2) if total else 0

    return jsonify({
        "success": True,
        "total_scans": total,
        "phishing_detections": phishing,
        "legitimate_scans": legitimate,
        "detection_rate": detection_rate,
        "classification_distribution": {
            "phishing": phishing,
            "legitimate": legitimate
        },
        "risk_distribution": risk_distribution,
        "recent_scans": [
    dict(scan) for scan in get_all_scans(limit=5)
]
    })

@main_bp.route("/scanner")
def scanner_page():
    return render_template("scanner.html")

@main_bp.route("/history")
def history_page():
    return render_template("history.html", scans=get_all_scans(limit=50))

@main_bp.route("/about")
def about_page():
    return render_template("about.html")
