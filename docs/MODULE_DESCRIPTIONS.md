# Dynamic Ticket Fare Optimizer - Module Descriptions

## Project Overview

**Project Name:** Dynamic Ticket Fare Optimizer  
**Project Type:** Flask-based Web Application  
**Core Functionality:** A comprehensive ticket booking system for buses, trains, and flights with ML-based dynamic fare pricing, user authentication, admin management, and ticket management features.

---

## Module Descriptions

### 1. Main Application Module (`app.py`)

**Location:** `app.py`

**Description:**  
The main entry point for the Flask application. It initializes the Flask app, sets the secret key, and registers all blueprints (routes modules) for different parts of the application.

**Key Components:**
- Flask app initialization
- Blueprint registration (auth_bp, admin_bp, booking_bp, tickets_bp)
- Secret key configuration for sessions

**Dependencies:**
- Flask
- Blueprint modules (auth, admin, booking, tickets)

---

### 2. Authentication Module (`routes/auth.py`)

**Location:** `routes/auth.py`

**Description:**  
Handles all user authentication and profile management functionality including registration, login, logout, password reset, and user profile viewing.

**Key Functions/Routes:**
| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Welcome page |
| `/register` | GET, POST | User registration with name, email, phone, password, security question/answer |
| `/login` | GET, POST | User login with email/password |
| `/logout` | GET | User logout and session clearing |
| `/profile` | GET | View user profile and booking history |
| `/forgot_password` | GET, POST | Password reset functionality |

**Key Features:**
- Secure password hashing using werkzeug.security
- Session management
- Security question/answer for password reset
- User profile with booking history display

**Dependencies:**
- Flask (Blueprint, render_template, request, session, redirect, url_for, flash)
- werkzeug.security (generate_password_hash, check_password_hash)
- db.db (get_db_connection)

---

### 3. Admin Module (`routes/admin.py`)

**Location:** `routes/admin.py`

**Description:**  
Comprehensive admin dashboard for managing the booking system, including vehicle management, booking oversight, analytics charts, and pricing simulation.

**Key Functions/Routes:**
| Route | Method | Description |
|-------|--------|-------------|
| `/admin/login` | GET, POST | Admin authentication (hardcoded: admin/admin123) |
| `/admin/dashboard` | GET | Main dashboard with revenue stats, booking analytics, ML fare predictions |
| `/admin/charts` | GET | Fare analytics and booking trends visualization |
| `/admin/price-simulation` | GET, POST | Dynamic pricing simulation with user-based discounts |
| `/admin/buses` | GET | Manage buses |
| `/admin/trains` | GET | Manage trains |
| `/admin/flights` | GET | Manage flights |
| `/admin/toggle-holiday-mode` | POST | Toggle holiday pricing mode |
| `/admin/<vehicle_type>/add` | GET, POST | Add new vehicle (bus/train/flight) |
| `/admin/<vehicle_type>/edit/<id>` | GET, POST | Edit existing vehicle |
| `/admin/<vehicle_type>/delete/<id>` | POST | Delete vehicle |
| `/admin/all-bookings` | GET | View all bookings |
| `/admin/logout` | GET | Admin logout |

**Key Features:**
- Revenue analytics (quarterly, monthly)
- ML-based fare predictions for different transport modes
- Holiday mode toggle for dynamic pricing
- Vehicle CRUD operations
- User discount calculation based on booking history
- Fare comparison analytics

**Dependencies:**
- Flask (Blueprint, render_template, request, session, redirect, url_for, flash, json)
- db.db (get_db_connection)
- utils (admin_required, predict_fare)
- datetime, timedelta

---

### 4. Booking Module (`routes/booking.py`)

**Location:** `routes/booking.py`

**Description:**  
Core booking flow handling passenger details, trip selection, vehicle browsing, seat selection, passenger information collection, journey review, and payment processing.

**Key Functions/Routes:**
| Route | Method | Description |
|-------|--------|-------------|
| `/passenger-details` | GET, POST | Collect primary passenger details |
| `/mode` | GET | Select transport mode (bus/train/flight) |
| `/trip-details/<mode>` | GET, POST | Enter source, destination, travel date |
| `/vehicles/<mode>` | GET | Display available vehicles for route |
| `/select-seat/<mode>/<vehicle_id>` | GET | Seat selection interface |
| `/confirm-seat` | POST | Confirm seat selection |
| `/passenger-info` | GET, POST | Collect passenger information for all travelers |
| `/get_passenger_details/<booking_id>` | GET | AJAX endpoint for passenger details |
| `/review_journey` | GET, POST | Review booking with security verification |
| `/payment/<fare>` | GET, POST | Payment processing with loyalty discounts |
| `/payment-success` | GET | Payment success confirmation |
| `/submit-review/<booking_id>` | GET, POST | Submit review for completed booking |

**Key Features:**
- Dynamic fare calculation using ML model
- Seat selection with gender-based safety logic
- Multiple passenger handling
- Security question verification before payment
- Loyalty-based discount system (₹50 for 2+ bookings, ₹100 for 5+, ₹150 for 10+)
- Pickup/drop point selection for buses

**Dependencies:**
- Flask (Blueprint, render_template, request, session, redirect, url_for, flash, jsonify)
- datetime (date)
- db.db (get_db_connection)
- utils (login_required, get_table_name, predict_fare)
- random (for demo seat booking simulation)

---

### 5. Tickets Module (`routes/tickets.py`)

**Location:** `routes/tickets.py`

**Description:**  
Handles ticket-related functionality including PDF ticket/certificate generation, journey tracking, booking history, ticket cancellation, and fare comparison analytics.

**Key Functions/Routes:**
| Route | Method | Description |
|-------|--------|-------------|
| `/download-certificate/<bid>` | GET | Generate booking certificate as PDF |
| `/download-ticket/<bid>` | GET | Generate digital ticket as PDF |
| `/track-journey/<bid>` | GET | Track journey details |
| `/bookings` | GET | View booking history with filters |
| `/cancel-ticket/<bid>` | GET, POST | Cancel ticket and process refund |
| `/refund-success/<bid>` | GET | Display refund details |
| `/track-location/<mode>/<vehicle_id>` | GET | Track vehicle live location |
| `/fare-chart` | GET | View fare charts |
| `/fare-comparison` | GET | Compare booked fares with current fares |

**Key Features:**
- PDF ticket generation using ReportLab
- PNR generation for trains
- Booking cancellation with automatic refund calculation
- Search and filter booking history
- Fare comparison analytics showing savings/differences

**Dependencies:**
- Flask (Blueprint, render_template, request, session, redirect, url_for, flash, send_file)
- db.db (get_db_connection)
- utils (login_required, predict_fare)
- reportlab (canvas, colors, pagesizes)
- io (BytesIO)
- random (for PNR generation)

---

### 6. Utilities Module (`utils.py`)

**Location:** `utils.py`

**Description:**  
Provides shared utility functions including ML model loading, fare prediction, authentication decorators, and table name mapping.

**Key Functions:**
| Function | Description |
|----------|-------------|
| `model` | Global ML model loaded from `ml/fare_model.pkl` |
| `get_table_name(mode)` | Maps transport mode to database table name (bus→buses, train→trains, flight→flights) |
| `predict_fare(base, total, available, travel_date_str)` | ML-based dynamic fare prediction considering demand, weekend, festival, holiday mode |
| `login_required(f)` | Decorator to enforce user authentication |
| `admin_required(f)` | Decorator to enforce admin authentication |

**Fare Prediction Logic:**
- Base multiplier: 1.0
- Festival/Holiday: 2.0-2.5x
- Weekend: 1.2-1.5x
- Last minute (<=1 day): 1.8x
- High demand (>80% booked): +20%
- Medium demand (>50% booked): +10%

**Dependencies:**
- functools (wraps)
- Flask (session, redirect, url_for)
- datetime (date, datetime)
- random
- joblib
- db.db (get_db_connection)

---

### 7. Database Module (`db/db.py`)

**Location:** `db/db.py`

**Description:**  
Centralized database connection handler using PyMySQL.

**Key Functions:**
| Function | Description |
|----------|-------------|
| `get_db_connection()` | Returns a PyMySQL connection with DictCursor |

**Configuration:**
- Host: localhost
- User: root
- Password: (empty)
- Database: ticket_fare
- Cursorclass: DictCursor
- Autocommit: False
- Charset: utf8mb4

---

### 8. ML Model Module (`models/model.py`)

**Location:** `models/model.py`

**Description:**  
Machine learning model for fare prediction based on base fare, demand factor, and season.

**Key Functions:**
| Function | Description |
|----------|-------------|
| `predict_fare(base_fare, demand_factor, season)` | Calculates fare with seasonal multipliers |

**Season Multipliers:**
- Normal: 1.0x
- Festival: 1.3x
- Peak: 1.5x

---

### 9. Demand Simulator Module (`models/simulator.py`)

**Location:** `models/simulator.py`

**Description:**  
Utility module for simulating demand factors.

**Key Functions:**
| Function | Description |
|----------|-------------|
| `generate_demand()` | Returns random demand value between 0.1 and 0.9 |

---

## Database Schema

### Tables Overview

| Table | Description |
|-------|-------------|
| **users** | User accounts with authentication data |
| **buses** | Bus vehicle information and availability |
| **trains** | Train vehicle information and availability |
| **flights** | Flight vehicle information and availability |
| **bookings** | Booking records with passenger details |
| **reviews** | User reviews and ratings |
| **settings** | System settings (e.g., holiday_mode) |

### Table Schemas

#### users
- id (INT, PK, AUTO_INCREMENT)
- name (VARCHAR)
- email (VARCHAR, UNIQUE)
- phone (VARCHAR)
- password (VARCHAR)
- security_question (VARCHAR)
- security_answer (VARCHAR)
- created_at (TIMESTAMP)

#### buses
- id (INT, PK, AUTO_INCREMENT)
- name, source, destination (VARCHAR)
- departure_time, arrival_time (TIME)
- base_fare (DECIMAL)
- seats_total, seats_available (INT)
- service, number (VARCHAR)
- payable_amount (DECIMAL) - added later

#### trains
- id (INT, PK, AUTO_INCREMENT)
- name, source, destination (VARCHAR)
- departure_time, arrival_time (TIME)
- base_fare, payable_amount (DECIMAL)
- seats_total, seats_available (INT)
- service, number, quota (VARCHAR)

#### flights
- id (INT, PK, AUTO_INCREMENT)
- name, source, destination (VARCHAR)
- departure_time, arrival_time (TIME)
- base_fare (DECIMAL)
- seats_total, seats_available (INT)
- service, number, class (VARCHAR)

#### bookings
- id (INT, PK, AUTO_INCREMENT)
- user_id, vehicle_id (INT, FK)
- mode (ENUM: bus/train/flight)
- seat, fare, passenger_name (VARCHAR/DECIMAL)
- pickup_point, drop_point (VARCHAR)
- booking_time (TIMESTAMP)
- total_fare (DECIMAL)
- status (ENUM: active/cancelled)

#### reviews
- id (INT, PK, AUTO_INCREMENT)
- user_id, booking_id, vehicle_id (INT, FK)
- mode (ENUM: bus/train/flight)
- rating (INT, 1-5)
- review_text (TEXT)
- created_at (TIMESTAMP)

#### settings
- id (INT, PK, AUTO_INCREMENT)
- key_name (VARCHAR, UNIQUE)
- value (VARCHAR)
- created_at, updated_at (TIMESTAMP)

---

## Key Features Summary

### User Features
1. **User Registration & Login** - Secure authentication with email/password
2. **Transport Mode Selection** - Choose between bus, train, or flight
3. **Dynamic Fare Display** - Real-time fare calculation using ML
4. **Seat Selection** - Interactive seat selection with gender safety
5. **Multiple Passenger Handling** - Book for multiple passengers
6. **Payment Processing** - Secure payment with loyalty discounts
7. **Digital Tickets** - PDF ticket generation
8. **Booking History** - View and manage past bookings
9. **Ticket Cancellation** - Cancel tickets with refund
10. **Reviews & Ratings** - Submit reviews for completed trips

### Admin Features
1. **Admin Dashboard** - Overview of all bookings and revenue
2. **Vehicle Management** - Add, edit, delete buses, trains, flights
3. **Analytics Charts** - Visual representation of fare trends
4. **Price Simulation** - Simulate dynamic pricing scenarios
5. **Holiday Mode** - Toggle festival pricing
6. **Booking Oversight** - View all system bookings

### Technical Features
1. **ML-based Dynamic Pricing** - Fare adjusts based on demand, timing, and season
2. **Session Management** - Secure session handling
3. **PDF Generation** - Dynamic ticket and certificate generation
4. **Database Transactions** - Proper transaction handling with rollback
5. **Security Decorators** - Route protection for authenticated users

---

## Technology Stack

- **Backend:** Python, Flask
- **Database:** MySQL (via PyMySQL)
- **ML:** Scikit-learn (Random Forest), Joblib
- **PDF Generation:** ReportLab
- **Frontend:** HTML, CSS, JavaScript (Jinja2 templates)
- **Authentication:** Werkzeug security

---

*Document generated for Dynamic Ticket Fare Optimizer Project*

