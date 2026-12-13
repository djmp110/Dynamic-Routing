import os
from flask import Flask, render_template
from config import Config
from db.database import db
from api.topology_routes import topology_bp
from api.protocol_routes import protocol_bp
from api.packet_routes import packet_bp
from api.failure_routes import failure_bp
from api.learning_routes import learning_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    from db import models  # noqa: F401 — registers ORM tables

    app.register_blueprint(topology_bp, url_prefix="/api/topology")
    app.register_blueprint(protocol_bp, url_prefix="/api/protocol")
    app.register_blueprint(packet_bp,   url_prefix="/api/packet")
    app.register_blueprint(failure_bp,  url_prefix="/api/failure")
    app.register_blueprint(learning_bp, url_prefix="/api/learning")

    @app.route("/")
    def dashboard():   return render_template("dashboard.html",      page="dashboard")
    @app.route("/topology")
    def topology():    return render_template("topology.html",       page="topology")
    @app.route("/routers")
    def routers():     return render_template("router_config.html",  page="routers")
    @app.route("/protocols")
    def protocols():   return render_template("protocols.html",      page="protocols")
    @app.route("/tables")
    def tables():      return render_template("routing_tables.html", page="tables")
    @app.route("/packet")
    def packet():      return render_template("packet_sim.html",     page="packet")
    @app.route("/learning")
    def learning():    return render_template("learning.html",       page="learning")
    @app.route("/challenges")
    def challenges():  return render_template("challenges.html",     page="challenges")
    @app.route("/history")
    def history():     return render_template("history.html",        page="history")
    @app.route("/settings")
    def settings():    return render_template("settings.html",       page="settings")

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)