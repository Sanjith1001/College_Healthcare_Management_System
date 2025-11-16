from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Doctor, DoctorOnCall
from datetime import datetime, date

bp = Blueprint('doctors', __name__, url_prefix='/api/doctors')

@bp.route('', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_doctors():
    doctors = Doctor.query.all()
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'specialization': d.specialization,
        'phone': d.phone,
        'email': d.email,
        'qualification': d.qualification,
        'experience_years': d.experience_years,
        'is_available': d.is_available
    } for d in doctors]), 200

@bp.route('', methods=['POST'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def add_doctor():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    doctor = Doctor(
        name=data['name'],
        specialization=data.get('specialization'),
        phone=data['phone'],
        email=data.get('email'),
        qualification=data.get('qualification'),
        experience_years=data.get('experience_years'),
        is_available=data.get('is_available', True)
    )
    
    db.session.add(doctor)
    db.session.commit()
    
    return jsonify({'message': 'Doctor added successfully', 'doctor_id': doctor.id}), 201

@bp.route('/oncall', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_oncall_schedule():
    date_str = request.args.get('date')
    if date_str:
        query_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        schedules = DoctorOnCall.query.filter_by(date=query_date).all()
    else:
        # Show all schedules from today onwards
        schedules = DoctorOnCall.query.filter(DoctorOnCall.date >= date.today()).order_by(DoctorOnCall.date).all()
    
    return jsonify([{
        'id': s.id,
        'doctor': {
            'id': s.doctor.id,
            'name': s.doctor.name,
            'specialization': s.doctor.specialization,
            'phone': s.doctor.phone
        },
        'date': s.date.isoformat(),
        'start_time': s.start_time.strftime('%H:%M'),
        'end_time': s.end_time.strftime('%H:%M'),
        'hostel_name': s.hostel_name,
        'notes': s.notes
    } for s in schedules]), 200

@bp.route('/oncall', methods=['POST'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def add_oncall_schedule():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    schedule = DoctorOnCall(
        doctor_id=data['doctor_id'],
        date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
        start_time=datetime.strptime(data['start_time'], '%H:%M').time(),
        end_time=datetime.strptime(data['end_time'], '%H:%M').time(),
        hostel_name=data.get('hostel_name'),
        notes=data.get('notes')
    )
    
    db.session.add(schedule)
    db.session.commit()
    
    return jsonify({'message': 'Schedule added successfully', 'schedule_id': schedule.id}), 201

@bp.route('/oncall/<int:id>', methods=['DELETE'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def delete_oncall_schedule(id):
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    schedule = DoctorOnCall.query.get_or_404(id)
    db.session.delete(schedule)
    db.session.commit()
    
    return jsonify({'message': 'Schedule deleted successfully'}), 200
