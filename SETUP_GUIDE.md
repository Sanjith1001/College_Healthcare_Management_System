# Institute Medical Emergency Management System - Setup Guide

## Prerequisites

- Docker & Docker Compose (recommended) OR
- Python 3.11+
- Node.js 18+
- MySQL 8.0+

## Quick Start with Docker (Recommended)

1. **Clone/Extract the project**
   ```bash
   cd institute-medical-emergency
   ```

2. **Start all services**
   ```bash
   docker-compose up --build
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000
   - MySQL: localhost:3306

4. **Login with demo credentials**
   - Admin: `admin` / `admin123`
   - Staff: `staff1` / `staff123`
   - Hostel Rep: `rep1` / `rep123`

## Manual Setup (Without Docker)

### 1. Database Setup

```bash
# Login to MySQL
mysql -u root -p

# Create database and import schema
CREATE DATABASE medical_emergency;
USE medical_emergency;
SOURCE database/schema.sql;
SOURCE database/seed.sql;
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and update DATABASE_URL if needed

# Run the backend
python run.py
```

Backend will run on http://localhost:5000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
echo "REACT_APP_API_URL=http://localhost:5000/api" > .env

# Start development server
npm start
```

Frontend will run on http://localhost:3000

## Testing the Application

### 1. Login
- Open http://localhost:3000
- Use demo credentials (admin/admin123)

### 2. Test Dashboard
- View analytics and statistics
- Check notifications
- View charts

### 3. Test Doctor Management
- Navigate to Doctors page
- View all doctors
- Check today's on-call schedule

### 4. Test Medicine Inventory
- Navigate to Medicines page
- View inventory across hostels
- Check low stock alerts
- Check expiring medicines

### 5. Test Medicine Search
- Navigate to Medicine Search
- Search for "Paracetamol"
- Click on result to view details

### 6. Test Share Requests
- Navigate to Share Requests
- View pending requests
- Approve/reject requests (admin/staff only)

### 7. Test Patient Management
- Navigate to Patients page
- View patient list
- Click "View Details" to see visit history

### 8. Test Emergency Reports
- Navigate to Emergency page
- View emergency reports
- Check severity levels

### 9. Test Disease Information
- Navigate to Diseases page
- Click on any disease card
- View detailed information

### 10. Test Snake Bite Info
- Navigate to Snake Bite page
- Click on snake type
- View first aid procedures

## API Testing with cURL

### Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### Get Medicines (with token)
```bash
curl -X GET http://localhost:5000/api/medicines \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Get Analytics
```bash
curl -X GET http://localhost:5000/api/reports/analytics \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Troubleshooting

### Docker Issues

**Port already in use:**
```bash
# Stop conflicting services
docker-compose down
# Or change ports in docker-compose.yml
```

**Database not initializing:**
```bash
# Remove volumes and restart
docker-compose down -v
docker-compose up --build
```

### Backend Issues

**MySQL connection error:**
- Check MySQL is running
- Verify DATABASE_URL in .env
- Ensure database exists

**Module not found:**
```bash
pip install -r requirements.txt
```

### Frontend Issues

**Cannot connect to API:**
- Check backend is running on port 5000
- Verify REACT_APP_API_URL in .env

**Dependencies error:**
```bash
rm -rf node_modules package-lock.json
npm install
```

## Database Schema Overview

### Core Tables
- `users` - Authentication and roles
- `doctors` - Doctor information
- `doctor_oncall` - On-call schedules
- `medicines` - Medicine catalog
- `medicine_inventory` - Stock per hostel
- `medicine_stock_logs` - Transaction history
- `share_requests` - Inter-hostel sharing
- `patients` - Patient records
- `patient_visits` - Consultation history
- `prescriptions` - Prescribed medicines
- `emergency_reports` - Emergency incidents
- `disease_info` - Common diseases
- `snake_bite_info` - Snake bite information
- `notifications` - System notifications
- `audit_logs` - Activity tracking

## Features Checklist

- [x] JWT Authentication
- [x] Role-based Access Control
- [x] Doctor Management & On-Call Scheduling
- [x] Medicine Inventory Management
- [x] Low Stock Alerts
- [x] Expiring Medicine Tracking
- [x] Medicine Information Search
- [x] Inter-Hostel Medicine Sharing
- [x] Patient Management
- [x] Visit & Prescription Tracking
- [x] Emergency Reporting
- [x] Snake Bite Emergency Module
- [x] Common Diseases Information
- [x] Notifications System
- [x] Analytics Dashboard
- [x] Downloadable Reports (CSV/PDF)
- [x] Audit Logging
- [x] Responsive UI

## Production Deployment

### Security Checklist
1. Change SECRET_KEY and JWT_SECRET_KEY
2. Use strong database passwords
3. Enable HTTPS
4. Configure CORS properly
5. Set up database backups
6. Enable rate limiting
7. Use environment-specific configs

### Environment Variables
```bash
# Backend
FLASK_ENV=production
SECRET_KEY=<strong-random-key>
JWT_SECRET_KEY=<strong-random-key>
DATABASE_URL=mysql+pymysql://user:pass@host:3306/db

# Frontend
REACT_APP_API_URL=https://api.yourdomain.com/api
```

## Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Verify all services are running: `docker-compose ps`
3. Review this guide and README.md

## License

MIT License - See LICENSE file for details
