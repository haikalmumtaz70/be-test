from .payment_channel_routes import channel_bp
from .status_routes import status_bp
from .tax_routes import tax_bp
from .selling_item_routes import selling_bp
from .dums_routes import dumm_bp

def register_routes(app):
    app.register_blueprint(channel_bp, url_prefix='/api/v1')
    app.register_blueprint(status_bp, url_prefix='/api/v1')
    app.register_blueprint(tax_bp, url_prefix='/api/v1')
    app.register_blueprint(selling_bp, url_prefix='/api/v1')
    app.register_blueprint(dumm_bp, url_prefix='/api/dump')