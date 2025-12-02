from flask import Flask
from .database import init_db
from .routes.frontend_routes import frontend_bp
from .routes.tasks_routes import bp as tasks_bp
import os


def create_app(username, password):
    init_db(username, password)

    # Configure template and static folders relative to src directory
    src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(__name__, 
                template_folder=os.path.join(src_dir, 'templates'),
                static_folder=os.path.join(src_dir, 'static'))
    
    # Secret key for session management
    app.secret_key = os.environ.get('SECRET_KEY', 'fml-secret-key-change-in-production')
    
    app.register_blueprint(tasks_bp, url_prefix="/tasks")
    app.register_blueprint(frontend_bp)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app

"""
if __name__ == "__main__":
    app = create_app(username="[redacted]", password="[redacted]")
    app.run(debug=True)
"""

def create_app_render():
    username = os.getenv("DB_USERNAME")
    password = os.getenv("DB_PASSWORD")
    return create_app(username, password)

app = create_app_render() 