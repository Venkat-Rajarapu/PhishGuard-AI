from io import BytesIO

from flask import Blueprint, jsonify, send_file

from app.database.scan_repository import (
    get_all_scans,
    get_scan_by_id
)

from app.services.report_service import (
    generate_pdf_report,
    generate_csv_report
)


reports_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/api/reports"
)


@reports_bp.route("/pdf/<int:scan_id>", methods=["GET"])
def download_pdf(scan_id):

    scan = get_scan_by_id(scan_id)

    if scan is None:
        return jsonify({
            "success": False,
            "error": "Scan record not found."
        }), 404

    pdf_data = generate_pdf_report(dict(scan))

    return send_file(
        BytesIO(pdf_data),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"phishguard_scan_{scan_id}.pdf"
    )


@reports_bp.route("/csv", methods=["GET"])
def download_csv():

    scans = get_all_scans(limit=10000)

    csv_data = generate_csv_report(scans)

    return send_file(
        BytesIO(csv_data),
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name="phishguard_scan_history.csv"
    )