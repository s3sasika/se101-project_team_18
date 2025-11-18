from flask import Flask
from database import init_db
from routes.tasks_routes import bp as tasks_bp

def create_app(username, password):
    init_db(username, password)

    app = Flask(__name__)
    app.register_blueprint(tasks_bp)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app

if __name__ == "__main__":
    app = create_app(username="s3sasika", password="passward")
    app.run(debug=True)
