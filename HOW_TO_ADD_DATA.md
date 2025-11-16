# How to Add Data Manually

## Quick Guide to Adding Data to Your Medical Emergency System

Since the web forms aren't fully implemented yet, here's how to add data directly to the database using MySQL commands.

---

## 1. Add a New Doctor

```sql
mysql -u root -p medical_emergency

INSERT INTO doctors (name, specialization, phone, email, qualification, experience_years, is_available) 
VALUES ('Dr. Your Name', 'Cardiology', '9999999999', 'doctor@email.com', 'MBBS, MD', 10, TRUE);

exit;
```

---

## 2. Add On-Call Schedule

```sql
mysql -u root -p medical_emergency

-- First, get the doctor ID
SELECT id, name FROM doctors;

-- Then add schedule (replace DOCTOR_ID with actual ID)
INSERT INTO doctor_oncall (doctor_id, date, start_time, end_time, hostel_name, notes) 
VALUES (DOCTOR_ID, '2025-11-11', '08:00:00', '14:00:00', 'Hostel A', 'Morning shift');

exit;
```

---

## 3. Add a New Medicine

```sql
mysql -u root -p medical_emergency

INSERT INTO medicines (name, generic_name, category, description, dosage_form, strength, manufacturer, side_effects, precautions, storage_conditions) 
VALUES (
    'Medicine Name',
    'Generic Name',
    'Category (e.g., Antibiotic)',
    'Description of the medicine',
    'Tablet',
    '500mg',
    'Manufacturer Name',
    'Side effects if any',
    'Precautions to take',
    'Store below 25°C'
);

exit;
```

---

## 4. Add Medicine to Inventory

```sql
mysql -u root -p medical_emergency

-- First, get the medicine ID
SELECT id, name FROM medicines;

-- Then add to inventory (replace MEDICINE_ID with actual ID)
INSERT INTO medicine_inventory (medicine_id, hostel_name, quantity, reorder_level, expiry_date, batch_number, unit_price) 
VALUES (MEDICINE_ID, 'Hostel A', 100, 20, '2026-12-31', 'BATCH123', 5.50);

exit;
```

---

## 5. Add a New Patient

```sql
mysql -u root -p medical_emergency

INSERT INTO patients (student_id, name, age, gender, blood_group, phone, email, hostel_name, room_number, emergency_contact_name, emergency_contact_phone, allergies, chronic_conditions) 
VALUES (
    'STU999',
    'Patient Name',
    21,
    'male',
    'O+',
    '9876543210',
    'patient@email.com',
    'Hostel A',
    '101',
    'Emergency Contact Name',
    '9876543211',
    'No known allergies',
    NULL
);

exit;
```

---

## 6. Dispense Medicine to Patient (Reduces Inventory)

```sql
mysql -u root -p medical_emergency

-- First, check current inventory
SELECT mi.id, m.name, mi.hostel_name, mi.quantity 
FROM medicine_inventory mi 
JOIN medicines m ON mi.medicine_id = m.id;

-- Reduce quantity (replace INVENTORY_ID and QUANTITY)
UPDATE medicine_inventory 
SET quantity = quantity - QUANTITY_TO_DISPENSE 
WHERE id = INVENTORY_ID;

-- Log the transaction
INSERT INTO medicine_stock_logs (medicine_id, hostel_name, transaction_type, quantity, previous_quantity, new_quantity, reason, performed_by) 
VALUES (
    MEDICINE_ID,
    'Hostel A',
    'out',
    QUANTITY_DISPENSED,
    OLD_QUANTITY,
    NEW_QUANTITY,
    'Dispensed to patient',
    1
);

exit;
```

---

## 7. Quick Examples

### Example: Add a complete doctor with schedule

```sql
mysql -u root -p medical_emergency

-- Add doctor
INSERT INTO doctors (name, specialization, phone, email, qualification, experience_years) 
VALUES ('Dr. Sarah Johnson', 'Dermatology', '9123456794', 'sarah@hospital.com', 'MBBS, MD', 7);

-- Get the doctor ID (it will be the last one)
SELECT LAST_INSERT_ID();

-- Add schedule for tomorrow
INSERT INTO doctor_oncall (doctor_id, date, start_time, end_time, hostel_name) 
VALUES (LAST_INSERT_ID(), DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:00:00', '17:00:00', 'Hostel B');

exit;
```

### Example: Add medicine and stock

```sql
mysql -u root -p medical_emergency

-- Add medicine
INSERT INTO medicines (name, generic_name, category, dosage_form, strength) 
VALUES ('Augmentin', 'Amoxicillin + Clavulanic Acid', 'Antibiotic', 'Tablet', '625mg');

-- Add to inventory
INSERT INTO medicine_inventory (medicine_id, hostel_name, quantity, reorder_level, expiry_date) 
VALUES (LAST_INSERT_ID(), 'Hostel A', 50, 15, '2026-06-30');

exit;
```

---

## 8. View Your Data

```sql
mysql -u root -p medical_emergency

-- View all doctors
SELECT * FROM doctors;

-- View on-call schedule
SELECT d.name, doc.date, doc.start_time, doc.end_time, doc.hostel_name 
FROM doctor_oncall doc 
JOIN doctors d ON doc.doctor_id = d.id 
ORDER BY doc.date DESC;

-- View medicines with inventory
SELECT m.name, mi.hostel_name, mi.quantity, mi.expiry_date 
FROM medicines m 
JOIN medicine_inventory mi ON m.id = mi.medicine_id;

-- View patients
SELECT student_id, name, hostel_name, room_number FROM patients;

exit;
```

---

## Tips

1. **Always check IDs first** before inserting related data
2. **Use LAST_INSERT_ID()** to get the ID of the just-inserted record
3. **Refresh your browser** after adding data to see changes
4. **Check for errors** - MySQL will tell you if something is wrong

---

## Restart Services After Adding Data

The web interface should automatically show new data, but if not:

```bash
# Refresh your browser
# Or restart backend if needed
cd backend
python run.py
```

---

## Need Help?

If you get errors, check:
1. Foreign key constraints (make sure referenced IDs exist)
2. Required fields (NOT NULL columns must have values)
3. Data types (dates, numbers, strings)
4. Unique constraints (student_id, email, etc.)
