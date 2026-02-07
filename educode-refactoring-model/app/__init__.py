from flask import Flask
from flask_cors import CORS
from app.config import config

def create_app(config_name='development'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Enable CORS for Unity integration
    CORS(app, resources={
        r"/api/*": {
            "origins": "*",  # In production, specify Unity client origin
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Register blueprints
    from app.controllers.refactoring_controller import refactoring_bp
    app.register_blueprint(refactoring_bp)
    
    @app.route('/')
    def index():
        return {
            "message": "EduCode Refactoring Model API",
            "version": "1.0.0",
            "status": "active"
        }
    
    return app
