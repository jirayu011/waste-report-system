import os

from flask import Flask, redirect, url_for

from config import Config
from routers.api import api_bp
from routers.dashboard import dashboard_bp
from routers.daily import daily_bp
from routers.monthly import monthly_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(daily_bp)
    app.register_blueprint(monthly_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.route("/")
    def index():
        return redirect(url_for("dashboard.index"))

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("APP_ENV", "development") == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)
