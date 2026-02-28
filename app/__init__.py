from flask import Flask

from app.routes.health import health_bp
from app.routes.ingest import ingest_bp
from app.routes.datasets import datasets_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB upload limit

    app.register_blueprint(health_bp)
    app.register_blueprint(ingest_bp)
    app.register_blueprint(datasets_bp)

    return app
