from pathlib import Path

from flask import Flask, jsonify

from app.config import DevelopmentConfig
from app.database import db
from app.routes.reports import reports_bp


def create_app(config_class=DevelopmentConfig):

    app = Flask(
        __name__,
        instance_relative_config=True
    )

    # Load application configuration
    app.config.from_object(config_class)

    # Validate secret key
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "SECRET_KEY environment variable must be configured."
        )

    # Create instance directory
    Path(app.instance_path).mkdir(
        parents=True,
        exist_ok=True
    )

    # Initialize database
    db.init_app(app)

    with app.app_context():
        db.init_db()

    # Import blueprints
    from app.routes.main import main_bp
    from app.routes.history import history_bp
    from app.routes.scan import scan_bp

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(scan_bp)
    app.register_blueprint(reports_bp)

    # Security headers
    @app.after_request
    def add_security_headers(response):

        response.headers["X-Content-Type-Options"] = "nosniff"

        response.headers["X-Frame-Options"] = "SAMEORIGIN"

        response.headers["Referrer-Policy"] = (
            "strict-origin-when-cross-origin"
        )

        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' https://cdn.jsdelivr.net; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "font-src 'self' data:; "
            "connect-src 'self'; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'self'"
        )

        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )

        return response

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):

        return jsonify({
            "success": False,
            "error": "Resource not found."
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):

        return jsonify({
            "success": False,
            "error": "HTTP method not allowed."
        }), 405

    @app.errorhandler(500)
    def internal_error(error):

        return jsonify({
            "success": False,
            "error": "Internal server error."
        }), 500

    return app