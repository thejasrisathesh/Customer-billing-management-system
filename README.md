# Customer Billing Management System
**Django + MySQL | Bootstrap 5**

---

## Technology Stack
- **Backend**: Django 5.x
- **Database**: MySQL (via PyMySQL)
- **Frontend**: Bootstrap 5.3, Bootstrap Icons
- **Authentication**: Django built-in Auth

---

## Prerequisites
- Python 3.10+
- MySQL 8.0+

---

## Step 1 — MySQL Setup

```sql
CREATE DATABASE ganesh_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ganesh_user'@'localhost' IDENTIFIED BY 'ganesh@123';
GRANT ALL PRIVILEGES ON ganesh_db.* TO 'ganesh_user'@'localhost';
FLUSH PRIVILEGES;
```

---

## Step 2 — Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate          # Linux/Mac
venv\Scripts\activate             # Windows

# Install dependencies
pip install -r requirements.txt
```

---

## Step 3 — Django Setup

```bash
cd ganesh_project

# Run migrations
python manage.py migrate

# Create superuser (Admin account)
python manage.py createsuperuser
# → Enter username, email, password

# Run development server
python manage.py runserver
```

---

## Step 4 — Access the Application

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/ | Main app (redirects to login) |
| http://127.0.0.1:8000/login/ | Login page |
| http://127.0.0.1:8000/dashboard/ | Dashboard |
| http://127.0.0.1:8000/customers/ | Customer management |
| http://127.0.0.1:8000/products/ | Product management |
| http://127.0.0.1:8000/bills/ | Bills list |
| http://127.0.0.1:8000/bills/create/ | Create new bill |
| http://127.0.0.1:8000/payments/ | Payment history |
| http://127.0.0.1:8000/reports/ | Reports dashboard |
| http://127.0.0.1:8000/admin/ | Django Admin Panel |

---

## Project Structure

```
ganesh_project/
├── ganesh_project/          # Project config
│   ├── settings.py          # MySQL config, installed apps
│   ├── urls.py              # Root URL dispatcher
│   ├── wsgi.py
│   └── asgi.py
├── billing/                 # Main app
│   ├── models.py            # Customer, Product, Bill, BillItem, Payment
│   ├── views.py             # All CRUD + report views
│   ├── urls.py              # App URL patterns
│   ├── forms.py             # ModelForms with validation
│   ├── admin.py             # Django admin registrations
│   ├── apps.py
│   ├── migrations/
│   │   └── 0001_initial.py
│   └── templates/billing/
│       ├── base.html        # Sidebar layout
│       ├── login.html
│       ├── dashboard.html
│       ├── customer_list.html
│       ├── customer_form.html
│       ├── customer_detail.html
│       ├── product_list.html
│       ├── product_form.html
│       ├── bill_list.html
│       ├── bill_form.html   # Dynamic multi-item form with JS
│       ├── bill_detail.html # Invoice view + payment entry
│       ├── payment_list.html
│       ├── confirm_delete.html
│       ├── reports_home.html
│       ├── report_daily.html
│       ├── report_monthly.html
│       ├── report_customer.html
│       ├── report_product.html
│       └── report_revenue.html
├── requirements.txt
└── README.md
```

---

## Database Tables

| Table | Key Fields |
|-------|-----------|
| `billing_customer` | id, customer_name, phone, created_at |
| `billing_product` | id, product_name, price, stock |
| `billing_bill` | id, invoice_number, customer_id, bill_date, total_amount |
| `billing_billitem` | id, bill_id, product_id, quantity, price |
| `billing_payment` | id, bill_id, amount, payment_method, payment_date |

---

## Features

### User Authentication
- Login / Logout
- Role-based access: **Admin** (is_staff) can delete records
- Staff-only: Admin Panel at `/admin/`

### Customer Management
- Add, Edit, Delete customers
- Search by name or phone
- Customer detail page with full bill history

### Product Management
- Add, Edit, Delete products
- Stock quantity management (auto-deducted on billing)
- Low stock alert (≤5 units) on dashboard

### Billing Module
- Create bills with multiple products
- Auto-generated invoice numbers (format: `INV-YYYYMMDD-XXXX`)
- Real-time subtotal & grand total calculation (JavaScript)
- Stock validation before bill creation

### Payment Management
- Record payments per bill (Cash, UPI, Card, Net Banking)
- Payment status: Paid / Partial / Unpaid
- Amount due validation

### Reports
- Daily sales (last 30 days)
- Monthly revenue (last 12 months)
- Customer-wise revenue ranking
- Product-wise sales analysis
- Total revenue by payment method

---

## Role Summary

| Action | Staff (Admin) | Regular User |
|--------|:---:|:---:|
| View all data | ✅ | ✅ |
| Add/Edit Customer, Product, Bill | ✅ | ✅ |
| Delete Customer/Product/Bill | ✅ | ❌ |
| Record Payments | ✅ | ✅ |
| View Reports | ✅ | ✅ |
| Access Django Admin | ✅ | ❌ |

---

## Troubleshooting

**MySQL connection error**
```
django.db.utils.OperationalError: (1045) Access denied
```
→ Double-check MySQL username, password, and GRANT permissions.

**PyMySQL not found**
```
pip install PyMySQL cryptography
```

**Static files not loading**
```bash
python manage.py collectstatic
```
