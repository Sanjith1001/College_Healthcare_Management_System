from app import db
from datetime import datetime
from sqlalchemy.dialects.mysql import JSON

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.Enum('admin', 'staff', 'hostel_rep'), nullable=False)
    hostel_name = db.Column(db.String(100))
    phone = db.Column(db.String(15))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Doctor(db.Model):
    __tablename__ = 'doctors'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100))
    phone = db.Column(db.String(15), nullable=False)
    email = db.Column(db.String(100))
    qualification = db.Column(db.String(200))
    experience_years = db.Column(db.Integer)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class DoctorOnCall(db.Model):
    __tablename__ = 'doctor_oncall'
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    hostel_name = db.Column(db.String(100))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    doctor = db.relationship('Doctor', backref='oncall_schedules')

class Medicine(db.Model):
    __tablename__ = 'medicines'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    generic_name = db.Column(db.String(200))
    category = db.Column(db.String(100))
    description = db.Column(db.Text)
    dosage_form = db.Column(db.String(50))
    strength = db.Column(db.String(50))
    manufacturer = db.Column(db.String(200))
    side_effects = db.Column(db.Text)
    precautions = db.Column(db.Text)
    storage_conditions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MedicineInventory(db.Model):
    __tablename__ = 'medicine_inventory'
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=False)
    hostel_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    reorder_level = db.Column(db.Integer, default=10)
    expiry_date = db.Column(db.Date)
    batch_number = db.Column(db.String(50))
    unit_price = db.Column(db.Numeric(10, 2))
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    medicine = db.relationship('Medicine', backref='inventory')

class MedicineStockLog(db.Model):
    __tablename__ = 'medicine_stock_logs'
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=False)
    hostel_name = db.Column(db.String(100), nullable=False)
    transaction_type = db.Column(db.Enum('in', 'out', 'expired', 'damaged', 'shared'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    previous_quantity = db.Column(db.Integer)
    new_quantity = db.Column(db.Integer)
    reason = db.Column(db.Text)
    performed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ShareRequest(db.Model):
    __tablename__ = 'share_requests'
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=False)
    from_hostel = db.Column(db.String(100), nullable=False)
    to_hostel = db.Column(db.String(100), nullable=False)
    requested_quantity = db.Column(db.Integer, nullable=False)
    approved_quantity = db.Column(db.Integer)
    status = db.Column(db.Enum('pending', 'approved', 'rejected', 'completed'), default='pending')
    urgency = db.Column(db.Enum('low', 'medium', 'high', 'critical'), default='medium')
    reason = db.Column(db.Text)
    requested_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    request_date = db.Column(db.DateTime, default=datetime.utcnow)
    response_date = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    medicine = db.relationship('Medicine', backref='share_requests')

class DiseaseInfo(db.Model):
    __tablename__ = 'disease_info'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100))
    symptoms = db.Column(db.Text)
    causes = db.Column(db.Text)
    treatment = db.Column(db.Text)
    prevention = db.Column(db.Text)
    severity = db.Column(db.Enum('mild', 'moderate', 'severe', 'critical'))
    is_contagious = db.Column(db.Boolean, default=False)
    first_aid = db.Column(db.Text)
    when_to_see_doctor = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SnakeBiteInfo(db.Model):
    __tablename__ = 'snake_bite_info'
    id = db.Column(db.Integer, primary_key=True)
    snake_type = db.Column(db.String(100), nullable=False)
    scientific_name = db.Column(db.String(100))
    venom_type = db.Column(db.Enum('neurotoxic', 'hemotoxic', 'cytotoxic', 'mixed'))
    is_venomous = db.Column(db.Boolean, default=True)
    identification_features = db.Column(db.Text)
    symptoms = db.Column(db.Text)
    first_aid_steps = db.Column(db.Text)
    dos = db.Column(db.Text)
    donts = db.Column(db.Text)
    antivenom_required = db.Column(db.Boolean, default=True)
    antivenom_name = db.Column(db.String(200))
    severity_level = db.Column(db.Enum('mild', 'moderate', 'severe', 'life_threatening'))
    image_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Patient(db.Model):
    __tablename__ = 'patients'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50), unique=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))  # Changed from Enum to String for MySQL compatibility
    blood_group = db.Column(db.String(5))
    phone = db.Column(db.String(15))
    email = db.Column(db.String(100))
    hostel_name = db.Column(db.String(100))
    room_number = db.Column(db.String(20))
    emergency_contact_name = db.Column(db.String(100))
    emergency_contact_phone = db.Column(db.String(15))
    allergies = db.Column(db.Text)
    chronic_conditions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PatientVisit(db.Model):
    __tablename__ = 'patient_visits'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'))
    visit_date = db.Column(db.DateTime, default=datetime.utcnow)
    chief_complaint = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    vital_signs = db.Column(JSON)
    notes = db.Column(db.Text)
    follow_up_date = db.Column(db.Date)
    visit_type = db.Column(db.Enum('consultation', 'emergency', 'follow_up'), default='consultation')
    patient = db.relationship('Patient', backref='visits')
    doctor = db.relationship('Doctor', backref='visits')

class Prescription(db.Model):
    __tablename__ = 'prescriptions'
    id = db.Column(db.Integer, primary_key=True)
    visit_id = db.Column(db.Integer, db.ForeignKey('patient_visits.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=False)
    dosage = db.Column(db.String(100), nullable=False)
    frequency = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(50))
    instructions = db.Column(db.Text)
    quantity_prescribed = db.Column(db.Integer)
    quantity_dispensed = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    visit = db.relationship('PatientVisit', backref='prescriptions')
    medicine = db.relationship('Medicine', backref='prescriptions')

class EmergencyReport(db.Model):
    __tablename__ = 'emergency_reports'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'))
    emergency_type = db.Column(db.String(100), nullable=False)
    severity = db.Column(db.Enum('low', 'medium', 'high', 'critical'), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(200))
    hostel_name = db.Column(db.String(100))
    reported_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'))
    status = db.Column(db.Enum('reported', 'in_progress', 'resolved', 'referred'), default='reported')
    action_taken = db.Column(db.Text)
    outcome = db.Column(db.Text)
    reported_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    patient = db.relationship('Patient', backref='emergency_reports')
    doctor = db.relationship('Doctor', backref='emergency_reports')

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    type = db.Column(db.Enum('low_stock', 'expiring_medicine', 'share_request', 'share_approved', 'emergency', 'system'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    priority = db.Column(db.Enum('low', 'medium', 'high'), default='medium')
    is_read = db.Column(db.Boolean, default=False)
    related_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    table_name = db.Column(db.String(50))
    record_id = db.Column(db.Integer)
    old_values = db.Column(JSON)
    new_values = db.Column(JSON)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
