# Admin Credentials

## Default Admin Account

**Username:** `admin`  
**Password:** `admin123`  
**Email:** admin@institute.edu  
**Role:** admin  

## Admin Privileges

The admin account has full access to:

### 1. All Hostels Data
- View inventory from all hostels
- View patients from all hostels
- View emergency reports from all hostels
- View share requests between all hostels

### 2. Doctors Management
- View all doctors
- Add new doctors
- Assign doctors to hostels
- Manage on-call schedules

### 3. Medicine Management
- View all medicines catalog
- Add new medicines
- View inventory across all hostels
- Add stock to any hostel
- Dispense medicines from any hostel

### 4. Patient Management
- View all patients across hostels
- Add new patients
- Create visits and assign to doctors
- Delete patients

### 5. Emergency Management
- View all emergency reports
- Create emergency reports
- Update emergency status

### 6. User Management
- Create new users (staff, hostel reps)
- Manage user roles
- View all users

## How to Create Admin Account

If the admin account doesn't exist or isn't working, run this SQL script:

```bash
mysql -u root -p < database/create_admin.sql
```

Or manually in MySQL:

```sql
USE medical_emergency;

DELETE FROM users WHERE username = 'admin';

INSERT INTO users (username, password_hash, email, full_name, role, hostel_name, phone, is_active) 
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIq.Xrm3VG', 'admin@institute.edu', 'System Administrator', 'admin', NULL, '9876543210', TRUE);
```

## Other Test Accounts

### Medical Staff
**Username:** `staff1`  
**Password:** `admin123`  
**Hostel:** Main Clinic  

### Hostel Representative A
**Username:** `rep1`  
**Password:** `admin123`  
**Hostel:** Hostel A  

### Hostel Representative B
**Username:** `rep2`  
**Password:** `admin123`  
**Hostel:** Hostel B  

## Troubleshooting

If login fails:

1. **Check if user exists:**
   ```sql
   SELECT * FROM users WHERE username = 'admin';
   ```

2. **Verify is_active is TRUE:**
   ```sql
   UPDATE users SET is_active = TRUE WHERE username = 'admin';
   ```

3. **Reset password:**
   ```sql
   UPDATE users 
   SET password_hash = '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIq.Xrm3VG' 
   WHERE username = 'admin';
   ```

4. **Check backend logs** for authentication errors

5. **Verify database connection** in backend/.env file
