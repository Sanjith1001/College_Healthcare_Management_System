from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Patient, PatientVisit, Prescription
from datetime import datetime

bp = Blueprint('patients', __name__, url_prefix='/api/patients')

@bp.route('', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_patients():
    hostel = request.args.get('hostel')
    query = Patient.query
    
    if hostel:
        query = query.filter_by(hostel_name=hostel)
    
    patients = query.all()
    
    result = []
    for p in patients:
        # Get latest visit
        latest_visit = PatientVisit.query.filter_by(patient_id=p.id)\
            .order_by(PatientVisit.visit_date.desc()).first()
        
        patient_data = {
            'id': p.id,
            'student_id': p.student_id,
            'name': p.name,
            'age': p.age,
            'gender': p.gender,
            'blood_group': p.blood_group,
            'phone': p.phone,
            'hostel_name': p.hostel_name,
            'room_number': p.room_number,
            'latest_visit': None
        }
        
        if latest_visit:
            patient_data['latest_visit'] = {
                'visit_date': latest_visit.visit_date.isoformat(),
                'chief_complaint': latest_visit.chief_complaint,
                'diagnosis': latest_visit.diagnosis
            }
        
        result.append(patient_data)
    
    return jsonify(result), 200

@bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_patient_detail(id):
    patient = Patient.query.get_or_404(id)
    
    return jsonify({
        'id': patient.id,
        'student_id': patient.student_id,
        'name': patient.name,
        'age': patient.age,
        'gender': patient.gender,
        'blood_group': patient.blood_group,
        'phone': patient.phone,
        'email': patient.email,
        'hostel_name': patient.hostel_name,
        'room_number': patient.room_number,
        'emergency_contact_name': patient.emergency_contact_name,
        'emergency_contact_phone': patient.emergency_contact_phone,
        'allergies': patient.allergies,
        'chronic_conditions': patient.chronic_conditions
    }), 200

@bp.route('', methods=['POST'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def add_patient():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    patient = Patient(
        student_id=data.get('student_id'),
        name=data['name'],
        age=data.get('age'),
        gender=data.get('gender'),
        blood_group=data.get('blood_group'),
        phone=data.get('phone'),
        email=data.get('email'),
        hostel_name=data.get('hostel_name'),
        room_number=data.get('room_number'),
        emergency_contact_name=data.get('emergency_contact_name'),
        emergency_contact_phone=data.get('emergency_contact_phone'),
        allergies=data.get('allergies'),
        chronic_conditions=data.get('chronic_conditions')
    )
    
    db.session.add(patient)
    db.session.commit()
    
    return jsonify({'message': 'Patient added successfully', 'patient_id': patient.id}), 201

@bp.route('/<int:id>/visits', methods=['GET'])
@jwt_required()
def get_patient_visits(id):
    visits = PatientVisit.query.filter_by(patient_id=id).order_by(PatientVisit.visit_date.desc()).all()
    
    return jsonify([{
        'id': v.id,
        'visit_date': v.visit_date.isoformat(),
        'doctor': {
            'id': v.doctor.id,
            'name': v.doctor.name,
            'specialization': v.doctor.specialization
        } if v.doctor else None,
        'chief_complaint': v.chief_complaint,
        'diagnosis': v.diagnosis,
        'vital_signs': v.vital_signs,
        'visit_type': v.visit_type,
        'prescriptions': [{
            'medicine': {
                'id': p.medicine.id,
                'name': p.medicine.name
            },
            'dosage': p.dosage,
            'frequency': p.frequency,
            'duration': p.duration
        } for p in v.prescriptions]
    } for v in visits]), 200

@bp.route('/<int:id>/visits', methods=['POST'])
@jwt_required()
def add_patient_visit(id):
    current_user = get_jwt_identity()
    if current_user['role'] not in ['admin', 'staff']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    visit = PatientVisit(
        patient_id=id,
        doctor_id=data.get('doctor_id'),
        chief_complaint=data.get('chief_complaint'),
        diagnosis=data.get('diagnosis'),
        vital_signs=data.get('vital_signs'),
        notes=data.get('notes'),
        follow_up_date=datetime.strptime(data['follow_up_date'], '%Y-%m-%d').date() if data.get('follow_up_date') else None,
        visit_type=data.get('visit_type', 'consultation')
    )
    
    db.session.add(visit)
    db.session.flush()
    
    # Add prescriptions
    if data.get('prescriptions'):
        for presc_data in data['prescriptions']:
            prescription = Prescription(
                visit_id=visit.id,
                medicine_id=presc_data['medicine_id'],
                dosage=presc_data['dosage'],
                frequency=presc_data['frequency'],
                duration=presc_data.get('duration'),
                instructions=presc_data.get('instructions'),
                quantity_prescribed=presc_data.get('quantity_prescribed')
            )
            db.session.add(prescription)
    
    db.session.commit()
    
    return jsonify({'message': 'Visit recorded successfully', 'visit_id': visit.id}), 201

@bp.route('/<int:id>', methods=['DELETE'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def delete_patient(id):
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    patient = Patient.query.get_or_404(id)
    
    # Delete associated visits and prescriptions first (cascade should handle this, but being explicit)
    PatientVisit.query.filter_by(patient_id=id).delete()
    
    db.session.delete(patient)
    db.session.commit()
    
    return jsonify({'message': 'Patient deleted successfully'}), 200
