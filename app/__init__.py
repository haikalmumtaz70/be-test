"""
Flask application factory (12-factor ready).

Fitur:
- Modular architecture dengan blueprint
- Shared components (database, helpers, middleware)
- Auto-registration error handlers
- JSON logging terstruktur

Cara Penggunaan:
    from app import create_app
    from app.shared import json_logger, success_response
    from app.modules import auth, product

    app = create_app()
    app.run(host="0.0.0.0", port=app.config["PORT"])
"""

from flask import Flask

# from app.modules.auth import auth_bp
# from app.modules.product import product_bp
from app.core import Config, init_extensions, db, migrate
from app.helpers import json_logger
from app.middleware.error_handler import register_error_handlers
from app.routes import register_routes
# from app.models.models import db_sqlalchemy




def create_app() -> Flask:
    """
    Bootstrap aplikasi Flask.

    1. Load konfigurasi dari environment variable.
    2. Inisialisasi extension (DB driver, Redis, BigQuery, migration).
    3. Daftarkan global error handler.
    4. Mount semua modul blueprint.

    Returns:
        Instance Flask yang siap dijalankan.
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # SQLAlchemy hanya untuk migrasi
    app.config["SQLALCHEMY_DATABASE_URI"] = Config.DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Initialize extensions & error handler
    init_extensions(app)
    register_error_handlers(app)
    
    
    # Register blueprints
    register_routes(app)
    # app.register_blueprint(auth_bp)
    # app.register_blueprint(product_bp)

    json_logger.info(
        "Flask application created successfully", extra={"env": Config.FLASK_ENV}
    )
    return app
