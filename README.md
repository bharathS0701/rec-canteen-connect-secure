# REC CANTEEN CONNECT

**Smart Multi-Canteen Pre-Ordering, Queue Management, Inventory & Relational DBMS System**

- **Institution:** Rajalakshmi Engineering College (REC), Chennai *(An Autonomous Institution | Affiliated to Anna University)*
- **Department:** Department of Computer Science & Design (CSD)
- **Official College Reference:** [https://rajalakshmi.org/](https://rajalakshmi.org/)

[![Live Website](https://img.shields.io/badge/Live%20Website-Visit%20App-6D28D9?style=for-the-badge&logo=railway&logoColor=white)](https://rec-canteen-web-production.up.railway.app/)
[![Backend](https://img.shields.io/badge/Backend-Python%20%7C%20Flask-2E1065?style=for-the-badge&logo=flask&logoColor=white)](#2-mandatory-technology-stack)
[![Database](https://img.shields.io/badge/Database-SQLAlchemy%20ORM-F5C451?style=for-the-badge&logo=postgresql&logoColor=211B2D)](#7-postgresql-database-architecture--relations)

---

## Live Website

**Deployed on Railway:** [https://rec-canteen-web-production.up.railway.app/](https://rec-canteen-web-production.up.railway.app/)

> Click the link or badge above to open the live production deployment of **REC Canteen Connect** directly in your browser.

---

## 1. Project Overview

**REC Canteen Connect** is a complete, production-ready, full-stack college canteen pre-ordering, digital billing, inventory control, and queue verification system engineered specifically for **Rajalakshmi Engineering College (REC), Chennai**.

The platform connects **12 campus dining counters and food outlets** across the Thandalam campus into one unified web portal supporting both students/faculty and canteen administrators:
- **Student & Faculty Portal:** Browse live menus across 12 campus outlets, search dishes, inspect product highlights (`/showcase`), place pre-orders via single-canteen cart validation, receive official receipts (`/receipt`) and unique canteen-prefixed queue tokens (e.g., `REC-BB-001`), and monitor live pickup status (`/orders/<id>`).
- **Administrative Console (`/admin`):** Role-protected portal featuring live KPI metrics (`/admin/dashboard`), canteen open/close management (`/admin/canteens`), product catalog CRUD (`/admin/products`), atomic stock & restock controls (`/admin/inventory`), UPI payment verification (`/admin/orders`, `/admin/payments`), sales analytics (`/admin/reports`), student directory (`/admin/students`), and live camera/manual QR token verification (`/admin/scanner`).
- **Dual-Session Architecture:** Uses isolated student and administrator session cookies (`DualCookieSessionInterface`), enabling secure concurrent evaluation and portal separation.

---

## 2. Mandatory Technology Stack

This system strictly implements the required pure architectural stack:

- **Frontend:**
  - Modern HTML5 semantic architecture.
  - Responsive CSS3 design system centralized in `frontend/css/rec-theme.css`.
  - Pure Vanilla JavaScript (ES6+) with Fetch API for all dynamic API communication.
  - Responsive CSS & JavaScript micro-interactions (e.g. Flying Add-to-Cart bezier animation, live cart badge bounce, loading shimmer skeletons).
  - Progressive Web App (PWA) configuration with `manifest.json` and `sw.js`.
  - **No React, Angular, Vue, Next.js, or Node.js.**
- **Backend:**
  - Python 3.10+ / 3.11.
  - Flask (`flask>=3.0.0`) with Flask-CORS (`flask-cors>=4.0.0`) modular blueprints (`auth_routes`, `student_routes`, `order_routes`, `admin_routes`).
  - Dual-cookie server-side session isolation (`DualCookieSessionInterface`) and authorization decorators (`@login_required`, `@admin_required`).
  - SQLAlchemy relational ORM (`sqlalchemy>=2.0.0`) with `psycopg2-binary` (PostgreSQL), `pymysql` / `cryptography` (MySQL), `qrcode` + `pillow` (digital pickup QR generation), and `python-dotenv`.
- **Database:**
  - Relational DBMS supporting **PostgreSQL** (`DATABASE_URL` in cloud production on Railway) and **MySQL** (`mysql+pymysql`, default local target `rec_canteen_db`), with seamless local SQLite fallback when offline.
  - 16 normalized relational tables (`Role`, `UserRole`, `User`, `Canteen`, `Category`, `Product`, `Inventory`, `InventoryTransaction`, `Cart`, `CartItem`, `Order`, `OrderItem`, `QueueToken`, `Payment`, `OrderStatusHistory`, `AuditLog`), constraints, foreign keys, row-level locking for atomic inventory reservations, and audit logging.
  - DDL and initial seeds in `database/schema.sql`, `database/seed.sql`, `database/rec_canteen_mysql.sql`, and `database/migrations/001_initial_schema.sql`.
- **Deployment:**
  - Live cloud hosting on **Railway** at [https://rec-canteen-web-production.up.railway.app/](https://rec-canteen-web-production.up.railway.app/).
  - Configured via environment variables (`PORT`, `DATABASE_URL`, `SECRET_KEY`, and admin configuration in `.env` — never committed to version control).

---

## 3. Official College Website Visual Branding

The user interface is designed using the verified visual identity of Rajalakshmi Engineering College:

- **Official Reference:** [https://rajalakshmi.org/](https://rajalakshmi.org/)
- **Color System (`frontend/css/rec-theme.css`):**
  - `--rec-primary: #6D28D9` (Primary Purple)
  - `--rec-primary-dark: #2E1065` (Deep Purple)
  - `--rec-violet: #8B5CF6` (Secondary Violet)
  - `--rec-lavender: #C4B5FD` (Accent Lavender)
  - `--rec-gold: #F5C451` (Warm Gold Accent)
  - `--rec-bg: #F8F7FC` (Soft Canvas)
  - `--rec-surface: #FFFFFF` (Pure Card Surface)
  - `--rec-text-primary: #211B2D` (Main Text)
  - `--rec-border: #E5E7EB`
  - `--rec-success: #10B981` | `--rec-warning: #F59E0B` | `--rec-danger: #EF4444` | `--rec-info: #3B82F6`
- **Official Crest & Typography:**
  - Official Rajalakshmi Engineering College Logo (`frontend/images/rec-logo.png` & `frontend/images/rec-badge.png`).
  - Google Fonts: `Montserrat` (Headers) and `Poppins` (Body & UI).
  - Clean vector logo embedded in:
    1. Student navigation header (left aligned).
    2. Mobile navigation bar.
    3. Student login and registration pages.
    4. Website footer.
    5. Admin login page.
    6. Admin dashboard sidebar.
- **Official Campus Mascot (`frontend/images/mascot-aadhi.svg`):**
  - **Aadhi the Blackbuck** (*Antelope cervicapra* - state animal of Tamil Nadu).
  - Represented as a sleek, dynamic, agile campus guide wearing the REC purple hoodie and holding a digital fast-pickup pass!

---

## 4. Campus Canteens & Menus (12 Counters)

The application maps and seeds 89 items across 12 campus dining outlets, accurately incorporating the menus from the uploaded files:

| ID | Canteen Name | Code | Campus Location | Highlights & Menu Categories |
|---|---|---|---|---|
| 1 | **Black Bug** | `BB` | Near Purple Square / Sports Complex | Mojitos & Coolers (Mint, Blue Lagoon, Passion Fruit), Sandwiches, Loaded Fries, Burgers & Nuggets |
| 2 | **Cafe Seva (Shop 1)** | `CS` | Main Academic Block Ground Floor | South Indian Tiffin (Idli, Ghee Roast, Pongal), Veg Biryani, Kothu Parotta, Egg Puff, Biscuits |
| 3 | **Domino's Veg Express** | `DOM` | Food Court Phase 1, Counter 3 | Veg Pizzas (Margherita, Farmhouse, Peppy Paneer), Stuffed Garlic Breads, Tacos, Choco Lava Cake |
| 4 | **Fresh Juice Corner** | `FJ` | Central Quadrangle Gazebo | 100% Pure Fruit Juices (Mosambi, Pomegranate, ABC Detox), Fresh Sugarcane Juice, Nannari Sarbath |
| 5 | **Hotspot** | `HS` | Library Avenue Walkway | Classic Masala Maggi, Cheese Maggi, South Indian Filter Coffee, Masala Chai, Bakery Buns |
| 6 | **Southern Spice Mess** | `SS` | Main Dining Block Level 1 | Full South Indian Meals Thali, Podi Thatte Idli, Medu Vada, Curd Rice |
| 7 | **Campus Chaat Corner** | `CC` | Near Mechanical Block | Pani Puri (Mineral Water), Sev Puri, Mumbai Pav Bhaji |
| 8 | **Brew & Bakes Kiosk** | `BBK` | IT & Biotech Block Lobby | Cafe Latte, Espresso, Blueberry Muffins, Cold Coffee with Ice Cream |
| 9 | **Roll & Shawarma Hub** | `RSH` | Food Court Phase 2, Counter 1 | Paneer Tikka Kathi Roll, Falafel Hummus Wrap, Schezwan Veg Roll |
| 10 | **Ice Cream & Waffles Spot** | `ICW` | Central Amenities Block | Belgian Chocolate Waffles, Death by Chocolate Sundaes, Milkshakes |
| 11 | **Night Owl Express** | `NOE` | Hostel Campus Entrance Gate | Late Night Maggi, Bun Butter Jam, Hot Bread Omelette, Badam Milk |
| 12 | **Healthy Harvest Bar** | `HHB` | Gym & Indoor Stadium Foyer | Seasonal Fruit Salad Bowls, Sprout & Corn Salads, Whey Protein Smoothies |

---

## 5. Security & Designated Admin Accounts

In accordance with strict security specifications:
- Only two designated administrator email accounts have access to `/admin` or administrative backend endpoints.
- Server-side email allowlist validation is enforced on every single administrative API via `@admin_required`.
- Passwords are encrypted using modern `scrypt` password hashing.
- Plaintext passwords or secrets are never exposed in frontend files.

### Administrator Setup
Administrator passwords are never stored in source code. Configure unique `ADMIN_1_PASSWORD` and `ADMIN_2_PASSWORD` values in your local, untracked `.env` file before first-time provisioning. Existing administrator accounts retain their database password hashes.


---

## 6. Project Directory Structure

```text
rec-canteen-connect-secure/
├── backend/
│   ├── app.py                      # Flask application factory & page routers
│   ├── config.py                   # Environment & security allowlist configuration
│   ├── database.py                 # SQLAlchemy relational connection & seed engine
│   ├── models.py                   # 16 Relational ORM models with serialization
│   ├── auth.py                     # Password hashing & @admin_required decorators
│   ├── generate_assets.py          # Visual asset generator for food & canteens
│   ├── routes/
│   │   ├── auth_routes.py          # Login, Register, Logout, Me endpoints
│   │   ├── student_routes.py       # Canteens, menus, cart operations, profile
│   │   ├── order_routes.py         # Checkout, order tracking, cancellation
│   │   └── admin_routes.py         # KPIs, orders, inventory restock, QR verify
│   └── services/
│       ├── order_service.py        # Atomic transaction order processing
│       ├── inventory_service.py    # Row-level locking & stock reservations
│       └── queue_service.py        # Unique token & QR code generation
├── frontend/
│   ├── index.html                  # Student landing page (Hero, mascot, search)
│   ├── login.html                  # Student sign-in
│   ├── register.html               # Student registration
│   ├── canteens.html               # All 12 canteens directory
│   ├── menu.html                   # Canteen menu, stock badges, add to cart
│   ├── cart.html                   # Shopping cart page
│   ├── checkout.html               # Checkout & payment method selection
│   ├── receipt.html                # Official printable/downloadable QR receipt
│   ├── orders.html                 # Student order history
│   ├── order-details.html          # Live digital queue ticket & timeline
│   ├── showcase.html               # Interactive campus food presentation carousel
│   ├── demo.html                   # Guided evaluation & demo walkthrough hub
│   ├── profile.html                # Student profile view & edit
│   ├── admin-login.html            # Protected admin portal login
│   ├── admin-dashboard.html        # Live KPI metrics & sales breakdown
│   ├── admin-canteens.html         # Canteen outlet administration
│   ├── admin-products.html         # Product catalog management
│   ├── admin-inventory.html        # Stock management & restock dialog
│   ├── admin-orders.html           # Orders table & status transitions
│   ├── admin-payments.html         # Payments ledger & reconciliation
│   ├── admin-reports.html          # Financial analytics & best sellers
│   ├── admin-students.html         # Registered student directory
│   ├── admin-scanner.html          # Camera QR scanner & token verification
│   ├── css/
│   │   ├── rec-theme.css           # Centralized college color palette & components
│   │   ├── student.css             # Student layout, cards, timeline, drawers
│   │   ├── admin.css               # Collapsible sidebar, metric cards, tables
│   │   └── animations.css          # Flying cart, badge bounce, pulse, shimmer
│   ├── js/
│   │   ├── api.js                  # Centralized Fetch API client & toasts
│   │   ├── auth.js                 # Authentication state & session manager
│   │   ├── cart.js                 # Cart state & flying animation
│   │   ├── student.js              # Menus, search, checkout & live polling
│   │   ├── admin.js                # Admin KPIs, order status, restock
│   │   └── qr-scanner.js           # Camera video stream & token validator
│   ├── images/
│   │   ├── logo.svg                # Official REC Institutional Crest Logo
│   │   ├── logo-badge.svg          # Compact REC emblem
│   │   ├── mascot-aadhi.svg        # Aadhi the Blackbuck agility mascot
│   │   ├── canteens/               # 13 Canteen visual banners
│   │   ├── food/                   # 90 Food photographs & thumbnails
│   │   └── qr/                     # Generated order QR codes
│   ├── manifest.json               # Progressive Web App manifest
│   └── sw.js                       # Service worker for offline asset caching
├── database/
│   ├── schema.sql                  # PostgreSQL DDL script for 16 tables
│   ├── seed.sql                    # Initial master seed data
│   ├── ER_DIAGRAM.md               # Detailed ER diagram, normal forms, sample SQL
│   └── migrations/
│       └── 001_initial_schema.sql
├── tests/
│   ├── test_api.py                       # Automated End-to-End API test suite
│   ├── test_auth_redirects_and_routes.py # Portal routing & RBAC redirect tests
│   ├── test_canteen_workflow.py          # Canteen status & ordering workflow tests
│   ├── test_session_isolation.py         # Dual student/admin cookie isolation tests
│   └── test_showcase_cart_and_progress.py# Showcase cart & queue progress tests
├── requirements.txt                # Python backend dependencies
├── .env.example                    # Safe environment variable template
├── .gitignore                      # Git exclusion rules
├── START_WEBSITE.bat               # Windows 1-Click Launch Script
└── README.md                       # Comprehensive Project Documentation
```

---

## 7. PostgreSQL Database Architecture & Relations

The relational schema implements 16 interconnected tables designed according to 3NF standards:

1. `roles` (admin, student, canteen_staff)
2. `users` (name, email, password_hash, roll no, department, batch)
3. `user_roles` (composite primary key junction)
4. `canteens` (12 campus counters with token codes `BB`, `CS`, `DOM`, `FJ`, etc.)
5. `categories` (17 food classifications)
6. `products` (item details, prices, discount prices, veg/non-veg, prep time)
7. `inventory` (quantity, low-stock threshold, sold out flag)
8. `inventory_transactions` (audit log of stock reservation, restock, cancellation)
9. `carts` (user active cart)
10. `cart_items` (items in cart)
11. `orders` (order number, subtotal, total, payment status, order status)
12. `order_items` (historical snapshot of product names and prices)
13. `payments` (payment references, status, verification timestamps)
14. `queue_tokens` (unique canteen tokens `REC-BB-001`, QR data, called flag)
15. `order_status_history` (audit trail of order lifecycle steps)
16. `audit_logs` (security and administrative action logs)

### Database Setup Instructions
1. **Using PostgreSQL:**
   ```bash
   # Create database
   psql -U postgres -c "CREATE DATABASE rec_canteen_db;"

   # Run schema and seed
   psql -U postgres -d rec_canteen_db -f database/schema.sql
   psql -U postgres -d rec_canteen_db -f database/seed.sql
   ```
2. **Seamless Fallback:**
   If neither PostgreSQL nor MySQL is reachable locally, the application automatically initializes a local SQLite relational file at `database/rec_canteen.db` with identical schema and seeds, ensuring 100% operational uptime without requiring manual database installation.

---

## 8. Deployment & Local Startup Instructions

### Cloud Deployment (Railway)
- **Live Website:** [https://rec-canteen-web-production.up.railway.app/](https://rec-canteen-web-production.up.railway.app/)
- **Runtime Entry Point:** `python backend/app.py` (binds `0.0.0.0:$PORT`).
- **Database Provisioning:** Initializes all 16 relational tables automatically on startup via SQLAlchemy using the configured `DATABASE_URL` service variable and serves both the REST APIs and static frontend files from `frontend/`.
- **Environment Configuration:** Set required variables (`SECRET_KEY`, `DATABASE_URL`, `PORT`, `ADMIN_1_EMAIL`, `ADMIN_2_EMAIL`, `ADMIN_1_PASSWORD`, `ADMIN_2_PASSWORD`, `DEBUG`) directly inside Railway service variables. See `.env.example` for the complete template — never commit real secrets or `.env` files to GitHub.

### Local Startup Instructions

#### Method A: Windows One-Click Startup Script
Double-click `START_WEBSITE.bat` in the project root:
1. Checks Python 3 environment.
2. Checks backend dependencies from `requirements.txt`.
3. Automatically launches the Flask server (`backend/app.py`).
4. Opens the default browser to `http://127.0.0.1:5000`.

#### Method B: Manual Command Line (Cross-Platform)
```powershell
# 1. Navigate to project root
cd rec-canteen-connect-secure

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Copy environment template and configure local values (keep .env untracked)
copy .env.example .env

# 4. Run backend application
python backend/app.py
```
Open your browser to:
- **Student Portal:** `http://127.0.0.1:5000`
- **Admin Portal:** `http://127.0.0.1:5000/admin/login`

---

## 9. Verification & Test Results

The automated end-to-end test suite (`tests/`) exercises authentication, single-canteen cart enforcement, queue token generation, stock deduction, dual-session isolation, and QR verification:
```powershell
python -m unittest discover -s tests -v
```
**Sample `tests/test_api.py` Output:**
```text
Ran 7 tests in 1.129s
OK
Verified 12 campus canteens are active.
Verified Black Bug menu with 24 products.
Student successfully authenticated: test.student@rajalakshmi.edu.in
Cross-canteen cart conflict correctly caught and prevented.
Cart quantity dynamically updated.
Generated Order #REC-ORD-20261025-0002 with Queue Token: REC-BB-002
Inventory successfully deducted: 57 -> 54
Unauthorized student access to /admin/dashboard blocked with HTTP 403.
Designated Admin 1 (bharath.s.2025.csd@rajalakshmi.edu.in) successfully verified.
Admin dashboard returned live metrics: 2 today's orders.
Designated Admin 2 (abdulrahim.u.2025.csd@rajalakshmi.edu.in) successfully verified.
QR Scanner verified token REC-BB-001 for canteen Black Bug
Full order fulfilment lifecycle completed successfully.
Restocked Product #1: 54 -> 79 units.
```

---

## 10. Summary of Implemented Features

1. **Official REC Visual Branding:** Full purple & gold palette, official institutional SVG logo, and Aadhi the Blackbuck agility mascot.
2. **12 Campus Outlets:** Complete menus for Black Bug, Cafe Seva, Domino's, Fresh Juice, Hotspot, and remaining campus counters.
3. **Smart Pre-Ordering:** Animated flying add-to-cart, quantity adjustment, single-canteen enforcement.
4. **Queue Management:** Canteen-specific sequential tokens (`REC-BB-012`, `REC-DOM-008`), generated QR codes, real-time status tracking timeline.
5. **Inventory Control:** Atomic stock reservations with row locking, low-stock warnings, and restock modal (+10, +25, +50, custom).
6. **QR Scanner & Counter Verification:** Live camera scanner view with manual token lookup and one-click fulfillment actions.
7. **Strict Admin Security:** Server-side email allowlist restricting access exclusively to `bharath.s.2025.csd@rajalakshmi.edu.in` and `abdulrahim.u.2025.csd@rajalakshmi.edu.in`.
8. **Relational Database Integrity:** 16 tables, 1NF/2NF/3NF design, historical price snapshotting, audit logging, and migrations.
9. **Responsive PWA:** Mobile bottom navigation, touch friendly controls, safe-area spacing, and offline manifest/service worker.
