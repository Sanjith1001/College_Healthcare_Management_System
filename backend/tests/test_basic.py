import pytest
from app import create_app, db
from app.models import User, Medicine, MedicineInventory

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_health_endpoint(client):
    """Test the health check endpoint"""
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json['status'] == 'ok'

def test_login_missing_credentials(client):
    """Test login with missing credentials"""
    response = client.post('/api/auth/login', json={})
    assert response.status_code == 400

def test_medicine_inventory_unauthorized(client):
    """Test accessing inventory without authentication"""
    response = client.get('/api/medicines/inventory')
    assert response.status_code == 401
