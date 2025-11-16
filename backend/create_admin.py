#!/usr/bin/env python3
"""
Script to create or reset admin user
Usage: python create_admin.py
"""

import sys
import bcrypt
from app import create_app, db
from app.models import User

def create_admin():
    app = create_app()
    
    with app.app_context():
        # Check if admin exists
        admin = User.query.filter_by(username='admin').first()
        
        if admin:
            print("Admin user already exists. Resetting password...")
            # Reset password
            password_hash = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            admin.password_hash = password_hash
            admin.is_active = True
            admin.email = 'admin@institute.edu'
            admin.full_name = 'System Administrator'
            admin.role = 'admin'
            admin.hostel_name = None
            admin.phone = '9876543210'
        else:
            print("Creating new admin user...")
            # Create new admin
            password_hash = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            admin = User(
                username='admin',
                password_hash=password_hash,
                email='admin@institute.edu',
                full_name='System Administrator',
                role='admin',
                hostel_name=None,
                phone='9876543210',
                is_active=True
            )
            db.session.add(admin)
        
        db.session.commit()
        
        print("\n✅ Admin user created/updated successfully!")
        print("\nCredentials:")
        print("  Username: admin")
        print("  Password: admin123")
        print("  Email: admin@institute.edu")
        print("  Role: admin")
        print("\nThe admin has access to:")
        print("  - All hostels data")
        print("  - All doctors")
        print("  - All patients")
        print("  - All medicines and inventory")
        print("  - All emergency reports")
        print("  - User management")

if __name__ == '__main__':
    try:
        create_admin()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
