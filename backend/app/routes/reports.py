from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import MedicineInventory, Medicine, Patient, EmergencyReport, ShareRequest
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
import pandas as pd
from datetime import datetime

bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@bp.route('/analytics', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_analytics():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # Get user info from request or use default
    user_hostel = request.args.get('hostel')  # Pass hostel from frontend
    print(f"DEBUG: Analytics requested for hostel: {user_hostel}")
    
    # Total medicines (global)
    total_medicines = Medicine.query.count()
    
    # Low stock count (filtered by hostel if applicable)
    low_stock_query = db.session.query(MedicineInventory).filter(
        MedicineInventory.quantity <= MedicineInventory.reorder_level
    )
    if user_hostel:
        low_stock_query = low_stock_query.filter(MedicineInventory.hostel_name == user_hostel)
    low_stock_count = low_stock_query.count()
    
    # Total patients (filtered by hostel if applicable)
    patients_query = Patient.query
    if user_hostel:
        patients_query = patients_query.filter(Patient.hostel_name == user_hostel)
    total_patients = patients_query.count()
    
    # Active emergencies (filtered by hostel if applicable)
    emergencies_query = EmergencyReport.query.filter(
        EmergencyReport.status.in_(['reported', 'in_progress'])
    )
    if user_hostel:
        emergencies_query = emergencies_query.filter(EmergencyReport.location.like(f'%{user_hostel}%'))
    active_emergencies = emergencies_query.count()
    
    # Pending share requests (filtered by hostel if applicable)
    shares_query = ShareRequest.query.filter_by(status='pending')
    if user_hostel:
        shares_query = shares_query.filter(
            db.or_(
                ShareRequest.from_hostel == user_hostel,
                ShareRequest.to_hostel == user_hostel
            )
        )
    pending_shares = shares_query.count()
    
    # Medicine categories distribution (from inventory in user's hostel)
    if user_hostel:
        category_stats = db.session.query(
            Medicine.category,
            db.func.count(db.distinct(MedicineInventory.medicine_id))
        ).join(MedicineInventory, Medicine.id == MedicineInventory.medicine_id)\
         .filter(MedicineInventory.hostel_name == user_hostel)\
         .group_by(Medicine.category).all()
    else:
        category_stats = db.session.query(
            Medicine.category,
            db.func.count(Medicine.id)
        ).group_by(Medicine.category).all()
    
    # Inventory by hostel (show only user's hostel or all)
    if user_hostel:
        hostel_inventory = db.session.query(
            MedicineInventory.hostel_name,
            db.func.sum(MedicineInventory.quantity)
        ).filter(MedicineInventory.hostel_name == user_hostel)\
         .group_by(MedicineInventory.hostel_name).all()
    else:
        hostel_inventory = db.session.query(
            MedicineInventory.hostel_name,
            db.func.sum(MedicineInventory.quantity)
        ).group_by(MedicineInventory.hostel_name).all()
    
    # Recent emergencies by type (filtered by hostel if applicable)
    emergency_query = db.session.query(
        EmergencyReport.emergency_type,
        db.func.count(EmergencyReport.id)
    )
    if user_hostel:
        emergency_query = emergency_query.filter(EmergencyReport.location.like(f'%{user_hostel}%'))
    emergency_stats = emergency_query.group_by(EmergencyReport.emergency_type).limit(10).all()
    
    return jsonify({
        'summary': {
            'total_medicines': total_medicines,
            'low_stock_count': low_stock_count,
            'total_patients': total_patients,
            'active_emergencies': active_emergencies,
            'pending_shares': pending_shares
        },
        'category_distribution': [{'category': c[0] or 'Uncategorized', 'count': c[1]} for c in category_stats],
        'hostel_inventory': [{'hostel': h[0], 'total_quantity': int(h[1])} for h in hostel_inventory],
        'emergency_types': [{'type': e[0], 'count': e[1]} for e in emergency_stats]
    }), 200

@bp.route('/inventory/csv', methods=['GET'])
@jwt_required()
def download_inventory_csv():
    hostel = request.args.get('hostel')
    
    query = db.session.query(
        Medicine.name,
        Medicine.generic_name,
        Medicine.category,
        MedicineInventory.hostel_name,
        MedicineInventory.quantity,
        MedicineInventory.reorder_level,
        MedicineInventory.expiry_date,
        MedicineInventory.batch_number
    ).join(MedicineInventory, Medicine.id == MedicineInventory.medicine_id)
    
    if hostel:
        query = query.filter(MedicineInventory.hostel_name == hostel)
    
    data = query.all()
    
    df = pd.DataFrame(data, columns=[
        'Medicine Name', 'Generic Name', 'Category', 'Hostel',
        'Quantity', 'Reorder Level', 'Expiry Date', 'Batch Number'
    ])
    
    output = BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return send_file(
        output,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'inventory_{datetime.now().strftime("%Y%m%d")}.csv'
    )

@bp.route('/inventory/pdf', methods=['GET'])
@jwt_required()
def download_inventory_pdf():
    hostel = request.args.get('hostel')
    
    query = db.session.query(
        Medicine.name,
        MedicineInventory.hostel_name,
        MedicineInventory.quantity,
        MedicineInventory.expiry_date
    ).join(MedicineInventory, Medicine.id == MedicineInventory.medicine_id)
    
    if hostel:
        query = query.filter(MedicineInventory.hostel_name == hostel)
    
    data = query.all()
    
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, height - 50, "Medicine Inventory Report")
    
    p.setFont("Helvetica", 10)
    p.drawString(50, height - 70, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    if hostel:
        p.drawString(50, height - 85, f"Hostel: {hostel}")
    
    # Table headers
    y = height - 120
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, y, "Medicine")
    p.drawString(250, y, "Hostel")
    p.drawString(350, y, "Quantity")
    p.drawString(450, y, "Expiry Date")
    
    # Table data
    p.setFont("Helvetica", 9)
    y -= 20
    
    for row in data:
        if y < 50:
            p.showPage()
            y = height - 50
            p.setFont("Helvetica", 9)
        
        p.drawString(50, y, str(row[0])[:30])
        p.drawString(250, y, str(row[1]))
        p.drawString(350, y, str(row[2]))
        p.drawString(450, y, str(row[3]) if row[3] else 'N/A')
        y -= 15
    
    p.save()
    buffer.seek(0)
    
    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'inventory_{datetime.now().strftime("%Y%m%d")}.pdf'
    )

@bp.route('/emergencies/csv', methods=['GET'])
@jwt_required()
def download_emergencies_csv():
    query = db.session.query(
        EmergencyReport.emergency_type,
        EmergencyReport.severity,
        EmergencyReport.description,
        EmergencyReport.location,
        EmergencyReport.status,
        EmergencyReport.reported_at
    )
    
    data = query.all()
    
    df = pd.DataFrame(data, columns=[
        'Emergency Type', 'Severity', 'Description', 'Location', 'Status', 'Reported At'
    ])
    
    output = BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return send_file(
        output,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'emergencies_{datetime.now().strftime("%Y%m%d")}.csv'
    )
