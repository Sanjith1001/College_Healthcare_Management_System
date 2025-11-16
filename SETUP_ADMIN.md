# Setup Admin Account

## Quick Setup

### Option 1: Using Python Script (Recommended)

```bash
cd backend
python create_admin.py
```

This will create or reset the admin account with:
- **Username:** admin
- **Password:** admin123

### Option 2: Using SQL Script

```bash
mysql -u root -p < database/create_admin.sql
```

Enter your MySQL root password when prompted.

### Option 3: Manual SQL

Connect to MySQL and run:

```sql
USE medical_emergency;

DELETE FROM users WHERE username = 'admin';

INSERT INTO users (username, password_hash, email, full_name, role, hostel_name, phone, is_active) 
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIq.Xrm3VG', 'admin@institute.edu', 'System Administrator', 'admin', NULL, '9876543210', TRUE);
```

## Verify Admin Account

After creating the admin, verify it works:

1. **Start the backend server:**
   ```bash
   cd backend
   python run.py
   ```

2. **Start the frontend:**
   ```bash
   cd frontend
   npm start
   ```

3. **Login with:**
   - Username: `admin`
   - Password: `admin123`

## Admin Access

Once logged in as admin, you will have access to:

✅ **All Hostels Data**
- View inventory from all hostels (no filtering)
- View patients from all hostels
- View emergency reports from all hostels

✅ **Doctors Management**
- View all doctors
- Add new doctors
- Assign doctors to any hostel
- Manage on-call schedules

✅ **Medicine Management**
- View complete medicines catalog
- Add new medicines
- View inventory across all hostels
- Add stock to any hostel
- Dispense medicines

✅ **Patient Management**
- View all patients
- Add new patients
- Create visits
- Assign patients to doctors

✅ **Emergency Management**
- View all emergency reports
- Create emergency reports

✅ **User Management**
- Create new users
- Manage roles

## Troubleshooting

### Login fails with "Invalid credentials"

1. Run the Python script again:
   ```bash
   cd backend
   python create_admin.py
   ```

2. Check if user exists in database:
   ```sql
   SELECT * FROM users WHERE username = 'admin';
   ```

3. Verify is_active is TRUE:
   ```sql
   UPDATE users SET is_active = TRUE WHERE username = 'admin';
   ```

### Backend not connecting to database

Check `backend/.env` file has correct database credentials:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=medical_emergency
```

### Port conflicts

- Backend runs on port 5001
- Frontend runs on port 3000
- MySQL runs on port 3306

Make sure these ports are available.
