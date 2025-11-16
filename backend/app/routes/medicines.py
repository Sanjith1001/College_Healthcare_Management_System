from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Medicine, MedicineInventory, MedicineStockLog, Notification
from datetime import datetime, timedelta

bp = Blueprint('medicines', __name__, url_prefix='/api/medicines')

@bp.route('', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_medicines():
    medicines = Medicine.query.all()
    return jsonify([{
        'id': m.id,
        'name': m.name,
        'generic_name': m.generic_name,
        'category': m.category,
        'description': m.description,
        'dosage_form': m.dosage_form,
        'strength': m.strength,
        'manufacturer': m.manufacturer
    } for m in medicines]), 200

@bp.route('/search', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def search_medicines():
    query = request.args.get('q', '')
    medicines = Medicine.query.filter(
        db.or_(
            Medicine.name.ilike(f'%{query}%'),
            Medicine.generic_name.ilike(f'%{query}%'),
            Medicine.category.ilike(f'%{query}%'),
            Medicine.dosage_form.ilike(f'%{query}%'),
            Medicine.manufacturer.ilike(f'%{query}%'),
            Medicine.strength.ilike(f'%{query}%')
        )
    ).all()
    
    return jsonify([{
        'id': m.id,
        'name': m.name,
        'generic_name': m.generic_name,
        'category': m.category,
        'description': m.description,
        'dosage_form': m.dosage_form,
        'strength': m.strength,
        'side_effects': m.side_effects,
        'precautions': m.precautions
    } for m in medicines]), 200

@bp.route('/<int:id>', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_medicine_detail(id):
    medicine = Medicine.query.get_or_404(id)
    inventory = MedicineInventory.query.filter_by(medicine_id=id).all()
    
    return jsonify({
        'id': medicine.id,
        'name': medicine.name,
        'generic_name': medicine.generic_name,
        'category': medicine.category,
        'description': medicine.description,
        'dosage_form': medicine.dosage_form,
        'strength': medicine.strength,
        'manufacturer': medicine.manufacturer,
        'side_effects': medicine.side_effects,
        'precautions': medicine.precautions,
        'storage_conditions': medicine.storage_conditions,
        'inventory': [{
            'hostel_name': inv.hostel_name,
            'quantity': inv.quantity,
            'reorder_level': inv.reorder_level,
            'expiry_date': inv.expiry_date.isoformat() if inv.expiry_date else None,
            'batch_number': inv.batch_number
        } for inv in inventory]
    }), 200

@bp.route('', methods=['POST'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def add_medicine():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.get_json()
        medicine = Medicine(
            name=data['name'],
            generic_name=data.get('generic_name'),
            category=data.get('category'),
            description=data.get('description'),
            dosage_form=data.get('dosage_form'),
            strength=data.get('strength'),
            manufacturer=data.get('manufacturer'),
            side_effects=data.get('side_effects'),
            precautions=data.get('precautions'),
            storage_conditions=data.get('storage_conditions')
        )
        
        db.session.add(medicine)
        db.session.commit()
        
        return jsonify({'message': 'Medicine added successfully', 'medicine_id': medicine.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/inventory', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_inventory():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    hostel = request.args.get('hostel')
    
    query = MedicineInventory.query
    if hostel:
        query = query.filter_by(hostel_name=hostel)
    # elif current_user['role'] == 'hostel_rep' and current_user['hostel_name']:
    #     query = query.filter_by(hostel_name=current_user['hostel_name'])
    
    inventory = query.all()
    
    return jsonify([{
        'id': inv.id,
        'medicine': {
            'id': inv.medicine.id,
            'name': inv.medicine.name,
            'generic_name': inv.medicine.generic_name,
            'category': inv.medicine.category
        },
        'hostel_name': inv.hostel_name,
        'quantity': inv.quantity,
        'reorder_level': inv.reorder_level,
        'expiry_date': inv.expiry_date.isoformat() if inv.expiry_date else None,
        'batch_number': inv.batch_number,
        'unit_price': float(inv.unit_price) if inv.unit_price else None,
        'is_low_stock': inv.quantity <= inv.reorder_level
    } for inv in inventory]), 200

@bp.route('/inventory', methods=['POST'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def add_inventory():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.get_json()
        print(f"DEBUG: Received data: {data}")  # Debug line
        
        # Validate required fields
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        if not data.get('medicine_id'):
            return jsonify({'error': 'Medicine ID is required'}), 400
        if not data.get('hostel_name') or data.get('hostel_name').strip() == '':
            return jsonify({'error': 'Hostel name is required'}), 400
        
        # Validate quantity
        quantity = data.get('quantity')
        if not quantity or quantity == '' or (isinstance(quantity, str) and quantity.strip() == ''):
            return jsonify({'error': 'Quantity is required'}), 400
        try:
            quantity_int = int(quantity)
            if quantity_int <= 0:
                return jsonify({'error': 'Quantity must be greater than 0'}), 400
        except (ValueError, TypeError) as e:
            print(f"DEBUG: Quantity validation error: {e}")
            return jsonify({'error': 'Quantity must be a valid number'}), 400
        
        print(f"DEBUG: Validated quantity: {quantity_int}")
        
        # Check if inventory already exists for this medicine, hostel, and batch
        batch_number = data.get('batch_number')
        if batch_number == '':
            batch_number = None
        
        print(f"DEBUG: Looking for existing inventory - medicine_id: {data['medicine_id']}, hostel: {data['hostel_name']}, batch: {batch_number}")
        
        existing = MedicineInventory.query.filter_by(
            medicine_id=data['medicine_id'],
            hostel_name=data['hostel_name'],
            batch_number=batch_number
        ).first()
        
        if existing:
            # Update existing inventory
            print(f"DEBUG: Found existing inventory, updating")
            previous_quantity = existing.quantity
            new_quantity = previous_quantity + quantity_int
            existing.quantity = new_quantity
            
            # Update other fields if provided
            if data.get('reorder_level'):
                existing.reorder_level = int(data['reorder_level'])
            if data.get('expiry_date') and data.get('expiry_date').strip():
                existing.expiry_date = datetime.strptime(data['expiry_date'], '%Y-%m-%d').date()
            if data.get('unit_price') and data.get('unit_price').strip():
                existing.unit_price = float(data['unit_price'])
            
            # Log the transaction
            log = MedicineStockLog(
                medicine_id=int(data['medicine_id']),
                hostel_name=data['hostel_name'],
                transaction_type='in',
                quantity=quantity_int,
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                reason='Stock added to existing batch',
                performed_by=None  # TEMPORARY: No user authentication yet
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({'message': 'Stock added to existing inventory', 'inventory_id': existing.id}), 200
        else:
            # Create new inventory entry
            print(f"DEBUG: Creating new inventory entry")
            
            # Parse expiry date if provided
            expiry_date = None
            if data.get('expiry_date') and data.get('expiry_date').strip():
                try:
                    expiry_date = datetime.strptime(data['expiry_date'], '%Y-%m-%d').date()
                    print(f"DEBUG: Parsed expiry date: {expiry_date}")
                except ValueError as e:
                    print(f"DEBUG: Error parsing expiry date: {e}")
                    return jsonify({'error': 'Invalid expiry date format'}), 400
            
            # Parse unit price if provided
            unit_price = None
            if data.get('unit_price') and data.get('unit_price').strip():
                try:
                    unit_price = float(data['unit_price'])
                except ValueError:
                    unit_price = None
            
            inventory = MedicineInventory(
                medicine_id=int(data['medicine_id']),
                hostel_name=data['hostel_name'],
                quantity=quantity_int,
                reorder_level=int(data.get('reorder_level', 10)),
                expiry_date=expiry_date,
                batch_number=batch_number,
                unit_price=unit_price
            )
            
            print(f"DEBUG: Inventory object created: {inventory}")
            db.session.add(inventory)
            
            # Log the transaction
            log = MedicineStockLog(
                medicine_id=int(data['medicine_id']),
                hostel_name=data['hostel_name'],
                transaction_type='in',
                quantity=quantity_int,
                previous_quantity=0,
                new_quantity=quantity_int,
                reason='Initial stock',
                performed_by=None  # TEMPORARY: No user authentication yet
            )
            db.session.add(log)
            
            print(f"DEBUG: About to commit to database")
            db.session.commit()
            print(f"DEBUG: Commit successful")
            
            return jsonify({'message': 'Inventory added successfully', 'inventory_id': inventory.id}), 201
    except Exception as e:
        db.session.rollback()
        import traceback
        print(f"DEBUG: Exception occurred: {str(e)}")
        print(f"DEBUG: Full traceback:\n{traceback.format_exc()}")
        return jsonify({'error': str(e)}), 500

@bp.route('/inventory/<int:id>/update', methods=['PUT'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def update_inventory(id):
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    # if current_user['role'] not in ['admin', 'staff']:
    #     return jsonify({'error': 'Unauthorized'}), 403
    
    inventory = MedicineInventory.query.get_or_404(id)
    data = request.get_json()
    
    previous_quantity = inventory.quantity
    new_quantity = data.get('quantity', inventory.quantity)
    transaction_type = data.get('transaction_type', 'in')
    
    inventory.quantity = new_quantity
    
    # Log the transaction
    log = MedicineStockLog(
        medicine_id=inventory.medicine_id,
        hostel_name=inventory.hostel_name,
        transaction_type=transaction_type,
        quantity=abs(new_quantity - previous_quantity),
        previous_quantity=previous_quantity,
        new_quantity=new_quantity,
        reason=data.get('reason'),
        performed_by=None  # TEMPORARY: No user authentication yet
    )
    db.session.add(log)
    
    # Check for low stock and create notification
    if new_quantity <= inventory.reorder_level:
        notification = Notification(
            user_id=None,  # System notification
            type='low_stock',
            title='Low Stock Alert',
            message=f'{inventory.medicine.name} stock is low in {inventory.hostel_name} ({new_quantity} units remaining)',
            priority='high'
        )
        db.session.add(notification)
    
    db.session.commit()
    
    return jsonify({'message': 'Inventory updated successfully'}), 200

@bp.route('/low-stock', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_low_stock():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    
    query = db.session.query(MedicineInventory).filter(
        MedicineInventory.quantity <= MedicineInventory.reorder_level
    )
    
    # if current_user['role'] == 'hostel_rep' and current_user['hostel_name']:
    #     query = query.filter_by(hostel_name=current_user['hostel_name'])
    
    low_stock = query.all()
    
    return jsonify([{
        'id': inv.id,
        'medicine': {
            'id': inv.medicine.id,
            'name': inv.medicine.name,
            'generic_name': inv.medicine.generic_name
        },
        'hostel_name': inv.hostel_name,
        'quantity': inv.quantity,
        'reorder_level': inv.reorder_level
    } for inv in low_stock]), 200

@bp.route('/expiring', methods=['GET'])
# @jwt_required()  # TEMPORARY: Disabled for testing
def get_expiring_medicines():
    # current_user = get_jwt_identity()  # TEMPORARY: Disabled
    days = int(request.args.get('days', 30))
    
    expiry_threshold = datetime.now().date() + timedelta(days=days)
    
    query = MedicineInventory.query.filter(
        MedicineInventory.expiry_date <= expiry_threshold,
        MedicineInventory.expiry_date >= datetime.now().date()
    )
    
    # if current_user['role'] == 'hostel_rep' and current_user['hostel_name']:
    #     query = query.filter_by(hostel_name=current_user['hostel_name'])
    
    expiring = query.all()
    
    return jsonify([{
        'id': inv.id,
        'medicine': {
            'id': inv.medicine.id,
            'name': inv.medicine.name,
            'generic_name': inv.medicine.generic_name
        },
        'hostel_name': inv.hostel_name,
        'quantity': inv.quantity,
        'expiry_date': inv.expiry_date.isoformat(),
        'days_to_expiry': (inv.expiry_date - datetime.now().date()).days
    } for inv in expiring]), 200
