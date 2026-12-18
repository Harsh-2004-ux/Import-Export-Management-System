# IEMS – Import & Export Management System

A full-stack, ERP-style web application designed to streamline international import and export operations. The platform provides centralized management of suppliers, customers, products, inventory, purchase orders, shipments, payments, employees, and business reports.

Built with **Python, Django 5.2, Django REST Framework (DRF), PostgreSQL, Django ORM, JWT Authentication, and Bootstrap 5**.

## 🚀 Key Features

### 1. Authentication & Authorization
- Secure user authentication using JWT and Django authentication.
- Role-based access control with Owner, Manager, and Employee roles.
- Protected routes and API endpoints.
- Password hashing and account management.

### 2. Dashboard & Analytics
- Interactive business dashboard with real-time statistics.
- Import and export order tracking.
- Revenue, inventory valuation, and payment analytics.
- Monthly business performance charts.
- Low-stock alerts and recent activity tracking.

### 3. Supplier & Customer Management
- Add, update, view, and delete supplier records.
- Manage customer profiles and company information.
- Search, filtering, and supplier/customer order history.

### 4. Inventory Management
- Product and category management.
- Track stock quantities and warehouse locations.
- Automatic low-stock alerts.
- Product pricing and inventory valuation.
- Inventory updates through approval workflows.

### 5. Import & Export Management
- Create and manage import/export orders.
- Automatic order ID generation.
- Track invoices, containers, and shipment details.
- Manage order status and payment information.
- Automatic stock updates with validation.

### 6. Inventory Approval System
- Employees can submit inventory modification requests.
- Managers and Owners can approve or reject requests.
- Automatic stock updates after approval.
- Transaction-based inventory operations.

### 7. Payment Management
- Track incoming and outgoing payments.
- Manage paid, pending, and partial payments.
- Link transactions with import/export orders.

### 8. Employee Management
- Manage employee profiles and departments.
- Role-based employee permissions.
- Employee account creation and management.

### 9. Reports & Audit Logs
- Generate CSV, Excel, and PDF reports.
- Track business transactions and inventory changes.
- Maintain audit logs for important user activities.
- Monitor business performance through analytics.

### 10. REST API
- RESTful APIs developed using Django REST Framework.
- JWT-based API authentication.
- CRUD operations for business resources.
- API filtering, searching, sorting, and pagination.
- Role-based API permissions.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Django 5.2 |
| API Development | Django REST Framework |
| Database | PostgreSQL (recommended configuration), SQLite (default development configuration) |
| ORM | Django ORM |
| Authentication | JWT, SimpleJWT |
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript |
| Data Visualization | Chart.js |
| Tables | DataTables |
| Reports | OpenPyXL, ReportLab |
| API Testing | Postman |
| Version Control | Git, GitHub |

## 📂 Project Structure

```text

Import-Export-Management-System/
│
├── accounts/       # User authentication and role management
├── api/            # Django REST Framework APIs
├── approvals/      # Inventory approval workflows
├── core/           # Notifications, audit logs and utilities
├── customers/      # Customer management
├── dashboard/      # Dashboard and business analytics
├── employees/      # Employee management
├── exports/        # Export order management
├── fixtures/       # Sample database data
├── imports/        # Import order management
├── inventory/      # Inventory and stock management
├── items/          # Item and product-related operations
├── payments/       # Payment management
├── reports/        # CSV, Excel and PDF reports
├── static/         # CSS, JavaScript and static assets
├── suppliers/      # Supplier management
├── templates/      # Django HTML templates
│
├── .gitignore
├── manage.py
├── README.md
└── requirements.txt

```

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.11+
- pip
- PostgreSQL (if using PostgreSQL)
- Git

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd iems
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

```bash
# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database:

```sql
CREATE DATABASE iems;
CREATE USER iems_user WITH PASSWORD 'your_password';

GRANT ALL PRIVILEGES ON DATABASE iems TO iems_user;
```

Configure the database in `iems/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'iems',
        'USER': 'iems_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

Install the PostgreSQL driver:

```bash
pip install psycopg2-binary
```

For production, store database credentials in environment variables instead of hardcoding them.

### 5. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Load Sample Data

```bash
python manage.py seed_data
```

### 7. Run the Development Server

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

## 🔐 Role-Based Access Control

| Functionality | Owner | Manager | Employee |
|---|---|---|---|
| View Dashboard | Yes | Yes | Yes |
| Manage Inventory | Yes | Yes | View only |
| Manage Suppliers | Yes | Yes | View only |
| Manage Customers | Yes | Yes | View only |
| Create Import/Export Orders | Yes | Yes | Yes |
| Manage Payments | Yes | Yes | No |
| Approve Inventory Requests | Yes | Yes | No |
| Manage Employees | Yes | Yes | Own profile |
| Generate Reports | Yes | Yes | No |
| Manage User Roles | Yes | No | No |
| View Audit Logs | Yes | No | No |

## 🔗 REST API Endpoints

Base URL:

```text
http://127.0.0.1:8000/api/
```

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/token/` | Obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET | `/api/auth/me/` | Get authenticated user |

### Main API Resources

| Endpoint | Description |
|---|---|
| `/api/suppliers/` | Supplier management |
| `/api/customers/` | Customer management |
| `/api/products/` | Product and inventory management |
| `/api/imports/` | Import order management |
| `/api/exports/` | Export order management |
| `/api/payments/` | Payment transactions |
| `/api/employees/` | Employee management |
| `/api/approvals/` | Inventory approval requests |

Protected endpoints require:

```http
Authorization: Bearer <access_token>
```

## 📊 Reports

The system supports downloadable business reports in:

- CSV
- Excel
- PDF

Reports include inventory, imports, exports, payments, profit/loss, monthly and yearly performance.

## 🔒 Security & Best Practices

- JWT-based authentication for API access.
- Password hashing using Django's authentication system.
- Role-based permissions and access control.
- Django ORM for database operations.
- Input validation and protected endpoints.
- Database transactions for critical inventory operations.
- Environment variables for production configuration.

## 🎯 Future Enhancements

- React.js-based frontend with a modern interactive dashboard.
- Advanced PostgreSQL query optimization and indexing.
- Real-time shipment tracking.
- Email and SMS notifications.
- Advanced procurement analytics.
- Cloud deployment and automated database backups.

## 👨‍💻 Developer

Developed as a full-stack Import & Export Management System to simplify business procurement, inventory tracking, order processing, and international trade operations.