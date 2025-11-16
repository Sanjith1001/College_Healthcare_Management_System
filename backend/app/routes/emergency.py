from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import EmergencyReport, SnakeBiteInfo, DiseaseInfo, Notification
from datetime import datetime

bp = Blueprint('emergency', __name__, url_prefix='/api/emergency')

@bp.route('/reports', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_emergency_reports():
    status = request.args.get('status')
    query = EmergencyReport.query
    
    if status:
        query = query.filter_by(status=status)
    
    reports = query.order_by(EmergencyReport.reported_at.desc()).all()
    
    return jsonify([{
        'id': r.id,
        'patient': {
            'id': r.patient.id,
            'name': r.patient.name,
            'student_id': r.patient.student_id
        } if r.patient else None,
        'emergency_type': r.emergency_type,
        'severity': r.severity,
        'description': r.description,
        'location': r.location,
        'hostel_name': r.hostel_name,
        'status': r.status,
        'reported_at': r.reported_at.isoformat(),
        'action_taken': r.action_taken
    } for r in reports]), 200

@bp.route('/reports', methods=['POST'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def create_emergency_report():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    data = request.get_json()
    
    report = EmergencyReport(
        patient_id=data.get('patient_id'),
        emergency_type=data['emergency_type'],
        severity=data['severity'],
        description=data['description'],
        location=data.get('location'),
        hostel_name=data.get('hostel_name'),
        reported_by=1,  # TEMPORARY: Use admin user ID
        doctor_id=data.get('doctor_id')
    )
    
    db.session.add(report)
    db.session.flush()
    
    # Create high-priority notification
    notification = Notification(
        user_id=None,
        type='emergency',
        title=f'Emergency: {data["emergency_type"]}',
        message=f'{data["severity"].upper()} emergency reported at {data.get("location", "unknown location")}',
        priority='high',
        related_id=report.id
    )
    db.session.add(notification)
    
    db.session.commit()
    
    return jsonify({'message': 'Emergency reported successfully', 'report_id': report.id}), 201

@bp.route('/reports/<int:id>', methods=['PUT'])
@jwt_required()
def update_emergency_report(id):
    current_user = get_jwt_identity()
    if current_user['role'] not in ['admin', 'staff']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    report = EmergencyReport.query.get_or_404(id)
    data = request.get_json()
    
    if 'status' in data:
        report.status = data['status']
    if 'action_taken' in data:
        report.action_taken = data['action_taken']
    if 'outcome' in data:
        report.outcome = data['outcome']
    if 'doctor_id' in data:
        report.doctor_id = data['doctor_id']
    
    if data.get('status') == 'resolved':
        report.resolved_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'message': 'Emergency report updated successfully'}), 200

@bp.route('/snake-bite', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_snake_bite_info():
    snake_type = request.args.get('type')
    
    query = SnakeBiteInfo.query
    if snake_type:
        query = query.filter(SnakeBiteInfo.snake_type.ilike(f'%{snake_type}%'))
    
    snakes = query.all()
    
    return jsonify([{
        'id': s.id,
        'snake_type': s.snake_type,
        'scientific_name': s.scientific_name,
        'venom_type': s.venom_type,
        'is_venomous': s.is_venomous,
        'identification_features': s.identification_features,
        'symptoms': s.symptoms,
        'first_aid_steps': s.first_aid_steps,
        'dos': s.dos,
        'donts': s.donts,
        'antivenom_required': s.antivenom_required,
        'antivenom_name': s.antivenom_name,
        'severity_level': s.severity_level
    } for s in snakes]), 200

@bp.route('/diseases', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_diseases():
    search = request.args.get('search')
    category = request.args.get('category')
    
    query = DiseaseInfo.query
    
    if search:
        query = query.filter(DiseaseInfo.name.ilike(f'%{search}%'))
    if category:
        query = query.filter_by(category=category)
    
    diseases = query.all()
    
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'category': d.category,
        'symptoms': d.symptoms,
        'causes': d.causes,
        'treatment': d.treatment,
        'prevention': d.prevention,
        'severity': d.severity,
        'is_contagious': d.is_contagious,
        'first_aid': d.first_aid,
        'when_to_see_doctor': d.when_to_see_doctor
    } for d in diseases]), 200

@bp.route('/diseases/<int:id>', methods=['GET'])
@jwt_required()
def get_disease_detail(id):
    disease = DiseaseInfo.query.get_or_404(id)
    
    return jsonify({
        'id': disease.id,
        'name': disease.name,
        'category': disease.category,
        'symptoms': disease.symptoms,
        'causes': disease.causes,
        'treatment': disease.treatment,
        'prevention': disease.prevention,
        'severity': disease.severity,
        'is_contagious': disease.is_contagious,
        'first_aid': disease.first_aid,
        'when_to_see_doctor': disease.when_to_see_doctor
    }), 200
