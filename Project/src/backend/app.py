from flask import Flask
from database import init_db
from src.backend.routes.tasks_routes import bp as tasks_bp
from src.backend.routes.frontend_routes import frontend_bp

def create_app(username, password):
    init_db(username, password)

    app = Flask(__name__)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(frontend_bp)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app

if __name__ == "__main__":
    app = create_app(username="s3sasika", password="password")
    app.run(debug=True)
