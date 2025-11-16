from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from dotenv import load_dotenv
import os

load_dotenv()

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql+pymysql://root:password@localhost:3306/medical_emergency')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = 86400  # 24 hours
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, origins=os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(','))
    
    # Register blueprints
    from app.routes import auth, doctors, medicines, patients, emergency, reports, share_requests, notifications, users
    
    app.register_blueprint(auth.bp)
    app.register_blueprint(doctors.bp)
    app.register_blueprint(medicines.bp)
    app.register_blueprint(patients.bp)
    app.register_blueprint(emergency.bp)
    app.register_blueprint(reports.bp)
    app.register_blueprint(share_requests.bp)
    app.register_blueprint(notifications.bp)
    app.register_blueprint(users.bp)
    
    @app.route('/api/health')
    def health():
        return {'status': 'ok', 'message': 'Medical Emergency Management API is running'}
    
    return app
