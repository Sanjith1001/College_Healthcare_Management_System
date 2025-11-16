# Institute Medical Emergency Management System

A comprehensive full-stack application for managing medical emergencies and clinic operations in educational institutes.

## Features

- Doctor On-Call Management
- Medicine Inventory & Stock Management
- Medicine Information & Search
- Inter-Hostel Medicine Sharing
- Snake Bite Emergency Module
- Common Diseases Information
- Patient Management & Visits
- Prescriptions & Treatment Tracking
- Emergency Reporting & Alerts
- Admin Analytics Dashboard
- Notifications (low stock, expiring medicines)
- Audit Logs
- Downloadable Reports (PDF/CSV)
- Role-based Access Control (Admin, Staff, Hostel Rep)

## Tech Stack

- **Backend**: Flask + SQLAlchemy + MySQL
- **Frontend**: React + Tailwind CSS
- **Database**: MySQL 8.0
- **Authentication**: JWT

## Project Structure

```
institute-medical-emergency/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── routes/
│   │   ├── utils/
│   │   └── config.py
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│   └── package.json
├── database/
│   ├── schema.sql
│   └── seed.sql
├── docker-compose.yml
└── README.md
```

## Quick Start

### Option 1: Docker (Recommended)

```bash
docker-compose up --build
```

Access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000
- MySQL: localhost:3306

### Option 2: Manual Setup

#### 1. Database Setup

```bash
mysql -u root -p
CREATE DATABASE medical_emergency;
mysql -u root -p medical_emergency < database/schema.sql
mysql -u root -p medical_emergency < database/seed.sql
```

#### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

#### 3. Frontend Setup

```bash
cd frontend
npm install
npm start
```

## Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Staff | staff1 | staff123 |
| Hostel Rep | rep1 | rep123 |

## API Documentation

### Authentication
- POST `/api/auth/login` - Login
- POST `/api/auth/register` - Register new user

### Doctors
- GET `/api/doctors` - List all doctors
- POST `/api/doctors` - Add doctor
- GET `/api/doctors/oncall` - Get on-call schedule

### Medicines
- GET `/api/medicines` - List medicines
- POST `/api/medicines` - Add medicine
- GET `/api/medicines/search?q=term` - Search medicines
- GET `/api/medicines/low-stock` - Low stock alerts

### Share Requests
- GET `/api/share-requests` - List requests
- POST `/api/share-requests` - Create request
- PUT `/api/share-requests/:id/approve` - Approve request

### Patients
- GET `/api/patients` - List patients
- POST `/api/patients` - Add patient
- GET `/api/patients/:id/visits` - Patient visit history

### Emergency
- POST `/api/emergency/report` - Report emergency
- GET `/api/emergency/snake-bite` - Snake bite info

### Reports
- GET `/api/reports/inventory` - Download inventory report
- GET `/api/reports/analytics` - Dashboard analytics

## Testing

```bash
cd backend
pytest tests/
```

## Environment Variables

Create `.env` file in backend directory:

```
FLASK_ENV=development
SECRET_KEY=your-secret-key
DATABASE_URL=mysql://root:password@localhost:3306/medical_emergency
JWT_SECRET_KEY=your-jwt-secret
```

## License

MIT
