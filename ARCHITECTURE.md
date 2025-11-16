# System Architecture

## Overview

The Institute Medical Emergency Management System is a three-tier web application designed to manage medical emergencies and clinic operations in educational institutes.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                          │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           React Frontend (Port 3000)                  │  │
│  │                                                        │  │
│  │  • Login/Authentication                               │  │
│  │  • Dashboard with Analytics                           │  │
│  │  • Doctor Management                                  │  │
│  │  • Medicine Inventory                                 │  │
│  │  • Patient Management                                 │  │
│  │  • Emergency Reports                                  │  │
│  │  • Disease & Snake Bite Info                         │  │
│  │  • Share Requests                                     │  │
│  │  • Notifications                                      │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/REST API
                            │ (JWT Authentication)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     APPLICATION LAYER                        │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Flask Backend API (Port 5000)                 │  │
│  │                                                        │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │         Route Handlers                          │ │  │
│  │  │  • auth.py - Authentication                     │ │  │
│  │  │  • doctors.py - Doctor management               │ │  │
│  │  │  • medicines.py - Inventory management          │ │  │
│  │  │  • patients.py - Patient records                │ │  │
│  │  │  • emergency.py - Emergency handling            │ │  │
│  │  │  • share_requests.py - Medicine sharing         │ │  │
│  │  │  • notifications.py - Alerts                    │ │  │
│  │  │  • reports.py - Analytics & Downloads           │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  │                                                        │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │         Business Logic                          │ │  │
│  │  │  • JWT token generation/validation              │ │  │
│  │  │  • Role-based access control                    │ │  │
│  │  │  • Stock transaction logging                    │ │  │
│  │  │  • Notification generation                      │ │  │
│  │  │  • Report generation (PDF/CSV)                  │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  │                                                        │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │         ORM Models (SQLAlchemy)                 │ │  │
│  │  │  • User, Doctor, Medicine, Patient              │ │  │
│  │  │  • Inventory, ShareRequest, Emergency           │ │  │
│  │  │  • Notification, AuditLog                       │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ SQL Queries
                            │ (PyMySQL)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                       DATA LAYER                             │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           MySQL Database (Port 3306)                  │  │
│  │                                                        │  │
│  │  Core Tables:                                         │  │
│  │  • users, doctors, doctor_oncall                     │  │
│  │  • medicines, medicine_inventory                     │  │
│  │  • medicine_stock_logs, share_requests               │  │
│  │  • patients, patient_visits, prescriptions           │  │
│  │  • emergency_reports                                 │  │
│  │  • disease_info, snake_bite_info                     │  │
│  │  • notifications, audit_logs                         │  │
│  │                                                        │  │
│  │  Views:                                               │  │
│  │  • low_stock_medicines                               │  │
│  │  • expiring_medicines                                │  │
│  │  • todays_oncall_doctors                             │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend (React)

**Technology Stack:**
- React 18.2
- React Router for navigation
- Axios for API calls
- Recharts for data visualization
- Lucide React for icons

**Key Features:**
- Single Page Application (SPA)
- JWT token storage in localStorage
- Role-based UI rendering
- Responsive design
- Real-time notifications

**Pages:**
1. Login - Authentication
2. Dashboard - Analytics and overview
3. Doctors - Doctor management and on-call schedule
4. Medicines - Inventory management
5. Medicine Search - Information lookup
6. Share Requests - Inter-hostel medicine sharing
7. Patients - Patient records and visits
8. Emergency - Emergency reports
9. Diseases - Common diseases information
10. Snake Bite - Snake bite emergency guide

### Backend (Flask)

**Technology Stack:**
- Flask 3.0
- SQLAlchemy ORM
- Flask-JWT-Extended for authentication
- Flask-CORS for cross-origin requests
- ReportLab for PDF generation
- Pandas for CSV exports

**API Endpoints:**

**Authentication:**
- POST `/api/auth/login` - User login
- POST `/api/auth/register` - User registration (admin only)
- GET `/api/auth/me` - Get current user

**Doctors:**
- GET `/api/doctors` - List all doctors
- POST `/api/doctors` - Add new doctor
- GET `/api/doctors/oncall` - Get on-call schedule
- POST `/api/doctors/oncall` - Add on-call schedule

**Medicines:**
- GET `/api/medicines` - List all medicines
- GET `/api/medicines/search` - Search medicines
- GET `/api/medicines/:id` - Get medicine details
- POST `/api/medicines` - Add new medicine
- GET `/api/medicines/inventory` - Get inventory
- POST `/api/medicines/inventory` - Add inventory
- PUT `/api/medicines/inventory/:id/update` - Update inventory
- GET `/api/medicines/low-stock` - Get low stock items
- GET `/api/medicines/expiring` - Get expiring medicines

**Share Requests:**
- GET `/api/share-requests` - List share requests
- POST `/api/share-requests` - Create share request
- PUT `/api/share-requests/:id/approve` - Approve request
- PUT `/api/share-requests/:id/reject` - Reject request

**Patients:**
- GET `/api/patients` - List patients
- GET `/api/patients/:id` - Get patient details
- POST `/api/patients` - Add patient
- GET `/api/patients/:id/visits` - Get visit history
- POST `/api/patients/:id/visits` - Add visit

**Emergency:**
- GET `/api/emergency/reports` - List emergency reports
- POST `/api/emergency/reports` - Create emergency report
- PUT `/api/emergency/reports/:id` - Update report
- GET `/api/emergency/snake-bite` - Get snake bite info
- GET `/api/emergency/diseases` - Get disease information
- GET `/api/emergency/diseases/:id` - Get disease details

**Notifications:**
- GET `/api/notifications` - Get notifications
- PUT `/api/notifications/:id/read` - Mark as read
- PUT `/api/notifications/mark-all-read` - Mark all as read
- GET `/api/notifications/unread-count` - Get unread count

**Reports:**
- GET `/api/reports/analytics` - Get dashboard analytics
- GET `/api/reports/inventory/csv` - Download inventory CSV
- GET `/api/reports/inventory/pdf` - Download inventory PDF
- GET `/api/reports/emergencies/csv` - Download emergencies CSV

### Database (MySQL)

**Schema Design:**

**User Management:**
- `users` - System users with roles (admin, staff, hostel_rep)

**Medical Staff:**
- `doctors` - Doctor information
- `doctor_oncall` - On-call schedules

**Medicine Management:**
- `medicines` - Medicine catalog
- `medicine_inventory` - Stock per hostel
- `medicine_stock_logs` - Transaction history
- `share_requests` - Inter-hostel sharing

**Patient Care:**
- `patients` - Patient records
- `patient_visits` - Consultation history
- `prescriptions` - Prescribed medicines

**Emergency:**
- `emergency_reports` - Emergency incidents
- `disease_info` - Common diseases
- `snake_bite_info` - Snake bite information

**System:**
- `notifications` - User notifications
- `audit_logs` - Activity tracking

## Security

### Authentication & Authorization
- JWT-based authentication
- Role-based access control (RBAC)
- Password hashing with bcrypt
- Token expiration (24 hours)

### API Security
- CORS configuration
- Request validation
- SQL injection prevention (ORM)
- XSS protection

### Data Security
- Sensitive data encryption
- Audit logging
- Database backups

## Scalability Considerations

### Current Architecture
- Monolithic backend
- Single database instance
- Suitable for small to medium institutes

### Future Enhancements
- Microservices architecture
- Database replication
- Caching layer (Redis)
- Load balancing
- Message queue for notifications
- Real-time updates (WebSockets)

## Deployment

### Docker Deployment
- Multi-container setup
- MySQL, Backend, Frontend containers
- Volume persistence for database
- Network isolation

### Manual Deployment
- Backend: WSGI server (Gunicorn)
- Frontend: Static file serving (Nginx)
- Database: MySQL server
- Reverse proxy: Nginx

## Monitoring & Logging

### Application Logs
- Flask application logs
- Error tracking
- API request logs

### Database Logs
- Query logs
- Slow query analysis
- Transaction logs

### Audit Logs
- User actions
- Data modifications
- System events

## Backup & Recovery

### Database Backup
- Daily automated backups
- Point-in-time recovery
- Backup retention policy

### Application Backup
- Configuration files
- Environment variables
- Static assets

## Performance Optimization

### Backend
- Database query optimization
- Connection pooling
- Caching frequently accessed data
- Pagination for large datasets

### Frontend
- Code splitting
- Lazy loading
- Asset optimization
- Browser caching

### Database
- Proper indexing
- Query optimization
- Regular maintenance
- Statistics updates

## Testing Strategy

### Unit Tests
- Model tests
- API endpoint tests
- Business logic tests

### Integration Tests
- API integration tests
- Database integration tests
- End-to-end workflows

### Manual Testing
- User acceptance testing
- Role-based access testing
- UI/UX testing

## Maintenance

### Regular Tasks
- Database optimization
- Log rotation
- Security updates
- Dependency updates
- Backup verification

### Monitoring
- System health checks
- Performance metrics
- Error rates
- User activity
