import os
from dotenv import load_dotenv
from datetime import timedelta

load_dotenv()
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from models import db


def create_app():
    app = Flask(__name__)

    # Database configuration
    db_user = os.environ.get("DB_USER", "classroom")
    db_pass = os.environ.get("DB_PASSWORD", "classroom123")
    db_host = os.environ.get("DB_HOST", "db")
    db_port = os.environ.get("DB_PORT", "5432")
    db_name = os.environ.get("DB_NAME", "classroom_db")

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # JWT configuration
    app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "super-secret-change-me")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=24)

    # Initialize extensions
    db.init_app(app)
    JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register blueprints
    from routes.auth import auth_bp
    from routes.classrooms import classrooms_bp
    from routes.announcements import announcements_bp
    from routes.assignments import assignments_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(classrooms_bp)
    app.register_blueprint(announcements_bp)
    app.register_blueprint(assignments_bp)

    # Create tables on startup
    with app.app_context():
        db.create_all()

    @app.route("/api/health", methods=["GET"])
    def health():
        return {"status": "ok"}, 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
