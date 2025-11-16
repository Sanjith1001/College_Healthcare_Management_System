from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import ShareRequest, MedicineInventory, MedicineStockLog, Notification, User
from datetime import datetime

bp = Blueprint('share_requests', __name__, url_prefix='/api/share-requests')

@bp.route('', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_share_requests():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    
    query = ShareRequest.query
    
    # if current_user['role'] == 'hostel_rep' and current_user['hostel_name']:
    #     query = query.filter(
    #         db.or_(
    #             ShareRequest.from_hostel == current_user['hostel_name'],
    #             ShareRequest.to_hostel == current_user['hostel_name']
    #         )
    #     )
    
    status = request.args.get('status')
    if status:
        query = query.filter_by(status=status)
    
    requests = query.order_by(ShareRequest.request_date.desc()).all()
    
    return jsonify([{
        'id': r.id,
        'medicine': {
            'id': r.medicine.id,
            'name': r.medicine.name,
            'generic_name': r.medicine.generic_name
        },
        'from_hostel': r.from_hostel,
        'to_hostel': r.to_hostel,
        'requested_quantity': r.requested_quantity,
        'approved_quantity': r.approved_quantity,
        'status': r.status,
        'urgency': r.urgency,
        'reason': r.reason,
        'request_date': r.request_date.isoformat(),
        'response_date': r.response_date.isoformat() if r.response_date else None,
        'notes': r.notes
    } for r in requests]), 200

@bp.route('', methods=['POST'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def create_share_request():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    data = request.get_json()
    
    # Verify requesting hostel has authority
    # if current_user['role'] == 'hostel_rep':
    #     if current_user['hostel_name'] != data['to_hostel']:
    #         return jsonify({'error': 'Can only request for your own hostel'}), 403
    
    share_request = ShareRequest(
        medicine_id=data['medicine_id'],
        from_hostel=data['from_hostel'],
        to_hostel=data['to_hostel'],
        requested_quantity=data['requested_quantity'],
        urgency=data.get('urgency', 'medium'),
        reason=data.get('reason'),
        requested_by=1  # TEMPORARY: Use admin user ID
    )
    
    db.session.add(share_request)
    
    # Create notification for source hostel
    notification = Notification(
        user_id=None,
        type='share_request',
        title='New Medicine Share Request',
        message=f'{data["to_hostel"]} requested {data["requested_quantity"]} units from {data["from_hostel"]}',
        priority='medium',
        related_id=share_request.id
    )
    db.session.add(notification)
    
    db.session.commit()
    
    return jsonify({'message': 'Share request created successfully', 'request_id': share_request.id}), 201

@bp.route('/<int:id>/approve', methods=['PUT'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def approve_share_request(id):
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    share_request = ShareRequest.query.get_or_404(id)
    data = request.get_json()
    
    approved_quantity = data.get('approved_quantity', share_request.requested_quantity)
    
    # Check if source hostel has enough stock
    source_inventory = MedicineInventory.query.filter_by(
        medicine_id=share_request.medicine_id,
        hostel_name=share_request.from_hostel
    ).first()
    
    if not source_inventory or source_inventory.quantity < approved_quantity:
        return jsonify({'error': 'Insufficient stock in source hostel'}), 400
    
    # Update share request
    share_request.status = 'approved'
    share_request.approved_quantity = approved_quantity
    share_request.approved_by = 1  # TEMPORARY: Use admin user ID
    share_request.response_date = datetime.utcnow()
    share_request.notes = data.get('notes')
    
    # Update inventories
    source_inventory.quantity -= approved_quantity
    
    # Log source transaction
    source_log = MedicineStockLog(
        medicine_id=share_request.medicine_id,
        hostel_name=share_request.from_hostel,
        transaction_type='shared',
        quantity=approved_quantity,
        previous_quantity=source_inventory.quantity + approved_quantity,
        new_quantity=source_inventory.quantity,
        reason=f'Shared with {share_request.to_hostel}',
        performed_by=None  # TEMPORARY: No user authentication yet
    )
    db.session.add(source_log)
    
    # Update or create destination inventory
    dest_inventory = MedicineInventory.query.filter_by(
        medicine_id=share_request.medicine_id,
        hostel_name=share_request.to_hostel
    ).first()
    
    if dest_inventory:
        previous_qty = dest_inventory.quantity
        dest_inventory.quantity += approved_quantity
    else:
        previous_qty = 0
        dest_inventory = MedicineInventory(
            medicine_id=share_request.medicine_id,
            hostel_name=share_request.to_hostel,
            quantity=approved_quantity,
            reorder_level=10
        )
        db.session.add(dest_inventory)
    
    # Log destination transaction
    dest_log = MedicineStockLog(
        medicine_id=share_request.medicine_id,
        hostel_name=share_request.to_hostel,
        transaction_type='shared',
        quantity=approved_quantity,
        previous_quantity=previous_qty,
        new_quantity=previous_qty + approved_quantity,
        reason=f'Received from {share_request.from_hostel}',
        performed_by=None  # TEMPORARY: No user authentication yet
    )
    db.session.add(dest_log)
    
    # Create notification
    notification = Notification(
        user_id=share_request.requested_by,
        type='share_approved',
        title='Share Request Approved',
        message=f'Your request for medicine has been approved ({approved_quantity} units)',
        priority='medium',
        related_id=share_request.id
    )
    db.session.add(notification)
    
    db.session.commit()
    
    return jsonify({'message': 'Share request approved successfully'}), 200

@bp.route('/<int:id>/reject', methods=['PUT'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def reject_share_request(id):
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    share_request = ShareRequest.query.get_or_404(id)
    data = request.get_json()
    
    share_request.status = 'rejected'
    share_request.approved_by = 1  # TEMPORARY: Use admin user ID
    share_request.response_date = datetime.utcnow()
    share_request.notes = data.get('notes', 'Request rejected')
    
    db.session.commit()
    
    return jsonify({'message': 'Share request rejected'}), 200

@bp.route('/<int:id>/receipt', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_receipt(id):
    share_request = ShareRequest.query.get_or_404(id)
    
    if share_request.status != 'approved':
        return jsonify({'error': 'Receipt only available for approved requests'}), 400
    
    # Get requester details
    from app.models import User
    requester = User.query.get(share_request.requested_by) if share_request.requested_by else None
    approver = User.query.get(share_request.approved_by) if share_request.approved_by else None
    
    # Get medicine details with batch info
    inventory = MedicineInventory.query.filter_by(
        medicine_id=share_request.medicine_id,
        hostel_name=share_request.to_hostel
    ).first()
    
    receipt_data = {
        'receipt_no': f'SR-{datetime.now().year}-{str(id).zfill(6)}',
        'share_request_id': share_request.id,
        'status': share_request.status,
        'requested_at': share_request.request_date.isoformat(),
        'responded_at': share_request.response_date.isoformat() if share_request.response_date else None,
        'generated_at': datetime.now().isoformat(),
        'requester': {
            'id': requester.id if requester else None,
            'name': requester.full_name if requester else 'Unknown',
            'role': requester.role if requester else 'Hostel Representative',
            'hostel_block': share_request.to_hostel,
            'phone': requester.phone if requester else 'N/A',
            'email': requester.email if requester else 'N/A'
        },
        'approver': {
            'id': approver.id if approver else None,
            'name': approver.full_name if approver else 'Medical Staff',
            'role': approver.role if approver else 'Chief Medical Officer',
            'phone': approver.phone if approver else 'N/A',
            'email': approver.email if approver else 'N/A'
        },
        'source_location': f'Hostel Clinic - {share_request.from_hostel}',
        'destination': f'{share_request.to_hostel} Clinic',
        'items': [{
            'medicine_id': share_request.medicine.id,
            'name': share_request.medicine.name,
            'brand': share_request.medicine.manufacturer,
            'batch_no': inventory.batch_number if inventory else 'N/A',
            'expiry_date': inventory.expiry_date.isoformat() if inventory and inventory.expiry_date else None,
            'quantity_issued': share_request.approved_quantity,
            'unit': share_request.medicine.dosage_form or 'unit',
            'unit_cost': float(inventory.unit_price) if inventory and inventory.unit_price else None,
            'total_cost': float(inventory.unit_price * share_request.approved_quantity) if inventory and inventory.unit_price else None,
            'stock_before': None,  # Can be calculated from logs if needed
            'stock_after': inventory.quantity if inventory else None
        }],
        'transaction_id': f'TXN-{id}',
        'note': share_request.reason or share_request.notes,
        'audit_id': f'audit-{id}',
        'generated_by': {
            'id': approver.id if approver else None,
            'name': approver.full_name if approver else 'System'
        }
    }
    
    return jsonify(receipt_data), 200
