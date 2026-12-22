from app.database.db import get_db


def save_scan(scan_data):

    db = get_db()

    cursor = db.execute(
        """
        INSERT INTO scans (
            url,
            classification,
            prediction,
            phishing_probability,
            legitimate_probability,
            risk_level,
            model_name,
            explanation
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            scan_data["url"],
            scan_data["classification"],
            scan_data["prediction"],
            scan_data["phishing_probability"],
            scan_data["legitimate_probability"],
            scan_data["risk_level"],
            scan_data["model_name"],
            scan_data.get("explanation")
        )
    )

    db.commit()

    return cursor.lastrowid


def get_all_scans(limit=50):

    db = get_db()

    return db.execute(
        """
        SELECT *
        FROM scans
        ORDER BY created_at DESC, id DESC
        LIMIT ?
        """,
        (limit,)
    ).fetchall()


def get_scan_by_id(scan_id):

    db = get_db()

    return db.execute(
        """
        SELECT *
        FROM scans
        WHERE id = ?
        """,
        (scan_id,)
    ).fetchone()


def get_scan_count():

    db = get_db()

    result = db.execute(
        "SELECT COUNT(*) FROM scans"
    ).fetchone()

    return result[0]