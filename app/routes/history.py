from flask import Blueprint, jsonify

from app.database.scan_repository import (
    get_all_scans,
    get_scan_by_id
)


history_bp = Blueprint(
    "history",
    __name__,
    url_prefix="/api/history"
)


@history_bp.route("/", methods=["GET"])
def history():

    scans = get_all_scans(limit=50)

    return jsonify({
        "success": True,
        "count": len(scans),
        "scans": [
            dict(scan) for scan in scans
        ]
    })


@history_bp.route("/<int:scan_id>", methods=["GET"])
def scan_details(scan_id):

    scan = get_scan_by_id(scan_id)

    if scan is None:

        return jsonify({
            "success": False,
            "error": "Scan record not found."
        }), 404

    return jsonify({
        "success": True,
        "scan": dict(scan)
    })