# 👔 NK FASHION - Retail POS Terminal & Inventory Management System

A high-performance, real-time Point of Sale (POS) and inventory ledger application designed explicitly for **NK FASHION**. Built using a Python Flask framework and an optimized SQLite database engine, this system features a minimalist user interface engineered for lightning-fast item lookups, automated checkout calculations, and direct, style-isolated thermal receipt printing.

---

# 🏗️ Architectural Overview: How This Project Was Built

This application was constructed incrementally using a modern Model-View-Controller (MVC) approach, transitioning from static user-interface wireframes into a fully unified, data-driven billing environment.

## 1. Database Schema Design & Migration Safeguards

- **Relational Backbone:** Programmed using `sqlite3` to map multiple operational entities, seamlessly linking `users`, `products`, `product_variants`, `customers`, `bills`, and `bill_items`.
- **Dynamic Table Migrations:** Implemented an automated database fallback synchronization engine inside `init_db()`. When the codebase checks for stored client profiles, it safely updates structures at runtime (e.g., executing an `ALTER TABLE` schema injection for customer loyalty balances) without dropping active business transaction rows or wiping existing manager history.

---

## 2. High-Speed Cash Register & Isolated Printing Pipelines

- **Reactive Cart Core:** Built with frontend JavaScript arrays that process real-time subtotals, compound tax configurations (18% default GST framework), and custom pricing reductions simultaneously.
- **Isolated Thermal Execution:** Bypassed traditional `@media print` CSS cascade bugs (which often cause blank preview screens on POS machines due to browser `body * { display: none }` inheritance). Developed a custom JavaScript framework that creates a standalone target context layout, copies the live receipt inner content, imports clean typography stylesheets directly, and prompts the browser print window before instantly closing. This guarantees crisp 80mm thermal outputs without touching the primary dashboard tree.

---

## 3. Financial Intelligence & Audit Streams

- **SQL Aggregation Matrices:** The `/reports` view uses query window parameters to fetch gross revenue fields, compute precise item ticket averages, track discount history, and group business performance across distribution variables like payment mode arrays (Cash, Card, UPI).
- **Table Interleaving & Aliases:** Resolved query ambiguity conflicts during complex `JOIN` calls by strictly scoping table aliases (`b.created_at`), keeping financial records clear even when multiple tables track overlapping operational indices.

---

## 4. CRUD Master Catalogs & Security Governance

- **Product Variant Arrays:** Engineered sub-tables that track distinct SKU variations (Size / Color) under single core catalog descriptors.
- **Inline Volume Multipliers:** Built specialized inventory loops for direct, single-click item stock corrections, immediately recalculating structural capital valuation metrics.
- **Security & Persistence Console:** Configured `werkzeug.security` routines (`generate_password_hash` and `check_password_hash`) to manage operator credentials alongside single-click binary backup mirror exports (`.db` files) for data archiving.

---

# 📂 System File Hierarchy

```text
nk-fashion-billing/
├── app.py                  # Primary view controller, database router & calculation loop
├── database.db             # Live SQLite relational database binary file (Git-ignored)
├── requirements.txt        # Live production environment dependency declarations
├── .gitignore              # Restricts runtime files and cache layers from cloud uploads
├── static/
│   ├── css/
│   │   └── style.css       # Core typography, dark minimalist themes & interface frames
│   └── js/
│       └── billing.js      # Cart arithmetic, state synchronization & isolated printing
├── database/
│   └── schema.sql          # Primary database DDL table configuration scripts
└── templates/
    ├── base.html           # Core workspace sidebar navigation panel layout
    ├── login.html          # Secure administrative authentication viewport
    ├── dashboard.html      # Real-time summary analytics overview panel
    ├── billing.html        # Interactive cashier point-of-sale layout grid
    ├── products.html       # SKU catalog master and item configuration modals
    ├── inventory.html      # Inline volume variance and asset valuation charts
    ├── customers.html      # Loyalty registry scorecards and buyer retention data
    └── settings.html       # Franchise profiling workspace and backup exports
```

---

# 🛠️ Technology Stack

### Backend

- Python
- Flask
- Werkzeug

### Database

- SQLite3

### Frontend

- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Jinja2
- Font Awesome

### Production Server

- Gunicorn WSGI HTTP Server

---

# ✨ Core Features

- 🔐 Secure Admin Login
- 🛍️ Product Management
- 📦 Inventory Management
- 👥 Customer Management
- 🧾 Fast Billing Interface
- 🖨️ Thermal Receipt Printing
- 📊 Sales Reports
- 💳 Multiple Payment Modes
- 🎁 Discount Management
- 🔍 Product Search
- 📈 Dashboard Analytics
- 💾 Database Backup
- 🔒 Password Hashing
- ⚡ High-Speed Checkout

---

# 🚀 Local Installation & Deployment

## 1. Clone the Repository

```bash
git clone https://github.com/Nityanand-Khule-24/nk-fashion-pos.git
cd nk-fashion-billing
```

---

## 2. Create Virtual Environment (Recommended)

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Run the Application

```bash
python app.py
```

Open your browser:

```
http://127.0.0.1:5000/
```

---

## Default Login Credentials

| Username | Password |
|----------|----------|
| admin | admin123 |

> **Note:** Change the default credentials after your first login.

---

# 🌐 Production Deployment

Run using Gunicorn:

```bash
gunicorn app:app
```

Example:

```bash
gunicorn --bind 0.0.0.0:8000 app:app
```

Suitable for deployment on:

- Render
- Railway
- VPS
- DigitalOcean
- AWS EC2

---



# 📋 Future Improvements

- Barcode Scanner Integration
- QR Code Billing
- GST Invoice PDF Export
- Email Receipts
- SMS Notifications
- Customer Loyalty Program
- Cloud Database Support
- Multi-Store Management
- Employee Attendance
- Supplier Management
- Purchase Orders
- Expense Tracking
- REST API
- Mobile Responsive Dashboard

---

# 📄 License

This project is developed for **NK FASHION**.

All rights reserved.

---

# 👨‍💻 Author

**Nityanand Khule**

Data Analyst | Python Developer | SQL | BigQuery | Flask | Power BI

GitHub:

```
https://github.com/yourusername
```

LinkedIn:

```
https://linkedin.com/in/yourprofile
```

Email:

```
nityanandkhule24@gmail.com
```

---

# ⭐ Support

If you found this project useful, please consider giving it a ⭐ on GitHub.

Happy Coding! 🚀