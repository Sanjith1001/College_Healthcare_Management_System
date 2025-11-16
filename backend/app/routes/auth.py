from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models import User
import bcrypt

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    user = User.query.filter_by(username=username).first()
    
    if not user or not user.is_active:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    if not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    access_token = create_access_token(identity={
        'id': user.id,
        'username': user.username,
        'role': user.role,
        'hostel_name': user.hostel_name
    })
    
    return jsonify({
        'access_token': access_token,
        'user': {
            'id': user.id,
            'username': user.username,
            'full_name': user.full_name,
            'email': user.email,
            'role': user.role,
            'hostel_name': user.hostel_name
        }
    }), 200

@bp.route('/register', methods=['POST'])
# @jwt_required()  # TEMPORARY: Allow public registration
def register():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] != 'admin':
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    password_hash = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    user = User(
        username=data['username'],
        password_hash=password_hash,
        email=data['email'],
        full_name=data['full_name'],
        role=data['role'],
        hostel_name=data.get('hostel_name'),
        phone=data.get('phone')
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User created successfully', 'user_id': user.id}), 201

@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    current_user = get_jwt_identity()
    user = User.query.get(current_user['id'])
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'full_name': user.full_name,
        'email': user.email,
        'role': user.role,
        'hostel_name': user.hostel_name,
        'phone': user.phone
    }), 200

@bp.route('/profile', methods=['PUT'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def update_profile():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # user = User.query.get(current_user['id'])
    
    # TEMPORARY: Get user from token or use default
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    user_data = localStorage.getItem('user') if hasattr(localStorage, 'getItem') else None
    
    # For now, get user ID from request or use admin
    user_id = request.json.get('user_id', 1)
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    # Update basic info
    if 'full_name' in data:
        user.full_name = data['full_name']
    if 'email' in data:
        # Check if email is already taken by another user
        existing = User.query.filter(User.email == data['email'], User.id != user.id).first()
        if existing:
            return jsonify({'error': 'Email already in use'}), 400
        user.email = data['email']
    if 'phone' in data:
        user.phone = data['phone']
    if 'hostel_name' in data:
        user.hostel_name = data['hostel_name']
    
    # Update password if provided
    if data.get('new_password'):
        if not data.get('current_password'):
            return jsonify({'error': 'Current password required'}), 400
        
        # Verify current password
        if not bcrypt.checkpw(data['current_password'].encode('utf-8'), user.password_hash.encode('utf-8')):
            return jsonify({'error': 'Current password is incorrect'}), 401
        
        # Set new password
        user.password_hash = bcrypt.hashpw(data['new_password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    db.session.commit()
    
    return jsonify({
        'message': 'Profile updated successfully',
        'user': {
            'id': user.id,
            'username': user.username,
            'full_name': user.full_name,
            'email': user.email,
            'role': user.role,
            'hostel_name': user.hostel_name,
            'phone': user.phone
        }
    }), 200
