from flask import Blueprint, jsonify, request, current_app

from app.services.scan_service import scan_url


scan_bp = Blueprint(
    "scan",
    __name__,
    url_prefix="/api"
)


@scan_bp.route("/scan", methods=["POST"])
def scan():

    if not request.is_json:
        return jsonify({
            "success": False,
            "error": "Content-Type must be application/json."
        }), 415

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Invalid JSON request."
        }), 400

    url = data.get("url")

    if not isinstance(url, str) or not url.strip():
        return jsonify({
            "success": False,
            "error": "Please provide a valid URL."
        }), 400

    try:
        result, status_code = scan_url(url)
        return jsonify(result), status_code

    except Exception:
        current_app.logger.exception(
            "Unexpected error occurred while processing URL scan."
        )

        return jsonify({
            "success": False,
            "error": "Unable to process the URL scan. Please try again later."
        }), 500