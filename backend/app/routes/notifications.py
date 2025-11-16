from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Notification

bp = Blueprint('notifications', __name__, url_prefix='/api/notifications')

@bp.route('', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_notifications():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    
    # Get all system-wide notifications (since auth is disabled)
    notifications = Notification.query.filter(
        Notification.user_id == None
    ).order_by(Notification.created_at.desc()).limit(50).all()
    
    return jsonify([{
        'id': n.id,
        'type': n.type,
        'title': n.title,
        'message': n.message,
        'priority': n.priority,
        'is_read': n.is_read,
        'created_at': n.created_at.isoformat()
    } for n in notifications]), 200

@bp.route('/<int:id>/read', methods=['PUT'])
@jwt_required()
def mark_as_read(id):
    notification = Notification.query.get_or_404(id)
    notification.is_read = True
    db.session.commit()
    
    return jsonify({'message': 'Notification marked as read'}), 200

@bp.route('/mark-all-read', methods=['PUT'])
@jwt_required()
def mark_all_read():
    current_user = get_jwt_identity()
    
    Notification.query.filter_by(user_id=current_user['id'], is_read=False).update({'is_read': True})
    db.session.commit()
    
    return jsonify({'message': 'All notifications marked as read'}), 200

@bp.route('/unread-count', methods=['GET'])
@jwt_required()
def get_unread_count():
    current_user = get_jwt_identity()
    
    count = Notification.query.filter(
        db.or_(
            Notification.user_id == current_user['id'],
            Notification.user_id == None
        ),
        Notification.is_read == False
    ).count()
    
    return jsonify({'count': count}), 200
