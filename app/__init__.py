import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from app.config import Config

db = SQLAlchemy()

def create_app():
    template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
    app = Flask(__name__, template_folder=template_dir)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    with app.app_context():
        from app.routes import register_routes
        register_routes(app)
        db.create_all()
        from app.init_data import init_mock_data
        init_mock_data()
    
    return app
