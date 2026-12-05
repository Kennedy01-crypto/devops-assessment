"""Notes: a minimal Flask + PostgreSQL web application."""
import os

from flask import Flask


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)

    # Configuration comes from the environment only; nothing secret is in the repo.
    app.config["DATABASE_URL"] = os.environ.get("DATABASE_URL")
    if test_config:
        app.config.update(test_config)

    if not app.config["DATABASE_URL"]:
        raise RuntimeError("DATABASE_URL is not set (see .env.example)")

    from . import db, routes

    db.init_app(app)
    app.register_blueprint(routes.bp)
    return app
