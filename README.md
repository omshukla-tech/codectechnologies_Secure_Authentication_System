# 🔒 Secure Authentication System

A production-ready authentication system built with Python Flask, PostgreSQL, JWT Authentication, bcrypt password hashing, and SQLAlchemy.

## ✨ Features

### Core Features
- **User Registration** - Secure sign-up with input validation
- **User Login** - Authenticated login with JWT tokens
- **JWT Token Authentication** - Access and refresh token system
- **Protected Routes** - JWT-required endpoints
- **Logout System** - Token revocation and session cleanup
- **Password Hashing** - bcrypt for secure password storage
- **Role-Based Access** - Admin and User roles with permissions
- **Token Expiration** - Configurable token lifetimes
- **Refresh Token System** - Automatic token rotation
- **Input Validation** - Client and server-side validation
- **Error Handling** - Comprehensive error pages and API errors
- **Secure API Responses** - JSON-only API endpoints

### Extra Features
- ✅ **Remember Me** - Extended session option
- ✅ **Show/Hide Password** - Toggle visibility toggle
- ✅ **Dark Mode UI** - Persistent theme preference
- ✅ **Login Attempt Limiter** - Account lockout after failed attempts
- ✅ **Activity Logging** - Complete audit trail
- ✅ **CSRF Protection** - Cross-site request forgery prevention
- ✅ **Security Headers** - Comprehensive HTTP security headers

## 🛠️ Technologies

| Technology | Purpose |
|------------|---------|
| Python Flask | Web framework |
| Flask-SQLAlchemy | ORM for database operations |
| PostgreSQL | Production database |
| Flask-JWT-Extended | JWT authentication |
| Flask-Bcrypt | Password hashing |
| Bootstrap 5 | Frontend UI framework |
| HTML/CSS/JS | Frontend development |
| Gunicorn | Production WSGI server |

## 📁 Project Structure

```
secure-auth-system/
├── app.py                   # Application entry point
├── config.py                # Configuration management
├── create_db.py             # Database setup and seeding
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables (gitignore)
├── .env.example             # Environment variables template
├── README.md                # This file
├── database/
│   └── __init__.py          # Database initialization
├── models/
│   ├── __init__.py          # Models package
│   ├── user.py              # User model with bcrypt
│   └── token.py             # Refresh token model
├── routes/
│   ├── __init__.py          # Routes package
│   ├── auth.py              # Authentication routes
│   └── main.py              # Dashboard and admin routes
├── utils/
│   ├── __init__.py          # Utils package
│   ├── decorators.py        # Custom decorators
│   ├── validators.py        # Input validation
│   └── logger.py            # Activity logging
├── templates/
│   ├── layout.html          # Base template
│   ├── register.html        # Registration page
│   ├── login.html           # Login page
│   ├── dashboard.html       # User dashboard
│   ├── admin.html           # Admin panel
│   └── errors/
│       ├── 403.html         # Forbidden page
│       ├── 404.html         # Not found page
│       └── 500.html         # Server error page
└── static/
    ├── css/
    │   └── style.css        # Custom styles
    └── js/
        └── main.js          # JavaScript functionality
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- PostgreSQL database
- pip (Python package manager)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd secure-auth-system
```

### 2. Set Up Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. PostgreSQL Database Setup

#### Option A: Using PostgreSQL CLI

```sql
-- Connect to PostgreSQL
sudo -u postgres psql

-- Create database
CREATE DATABASE auth_system;

-- Create user (optional)
CREATE USER auth_user WITH PASSWORD 'your_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE auth_system TO auth_user;

-- Exit
\q
```

#### Option B: Using pgAdmin

1. Open pgAdmin
2. Right-click on "Databases" → "Create" → "Database"
3. Name: `auth_system`
4. Save and configure connection details in `.env`

### 5. Configure Environment Variables

Copy `.env.example` to `.env` and update the values:

```bash
cp .env.example .env
```

Edit the `.env` file:

```env
SECRET_KEY=your-random-secret-key-here
FLASK_ENV=development
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/auth_system
JWT_SECRET_KEY=your-jwt-secret-key-here
```

**Generate secure keys:**
```bash
# Generate a random SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"
```

### 6. Initialize the Database

```bash
# Create database tables
python create_db.py

# (Optional) Create tables and seed admin user
python create_db.py --seed
```

### 7. Run the Application

```bash
# Development mode
python app.py

# OR using Flask CLI
flask run --host=0.0.0.0 --port=5000

# OR using gunicorn (production)
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 8. Access the Application

Open your browser and navigate to: **http://localhost:5000**

### Default Admin Credentials (if seeded)

- **Username:** `admin`
- **Email:** `admin@secureauth.com`
- **Password:** `Admin@123456`

⚠️ **CHANGE THE DEFAULT ADMIN PASSWORD IMMEDIATELY AFTER FIRST LOGIN!**

## 📡 API Endpoints

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|---------------|
| GET | `/login` | Login page | Public |
| POST | `/login` | User authentication | Public |
| GET | `/register` | Registration page | Public |
| POST | `/register` | User registration | Public |
| POST | `/logout` | User logout | Authenticated |
| POST | `/refresh` | Refresh access token | Refresh Token |
| GET | `/` | Home page | Public |
| GET | `/dashboard` | User dashboard | JWT Required |
| GET | `/admin` | Admin panel | Admin Required |
| GET | `/check-auth` | Check auth status | Public |
| GET | `/api/users` | List all users | Admin Required |
| POST | `/api/users/:id/toggle-active` | Toggle user status | Admin Required |
| POST | `/api/users/:id/change-role` | Change user role | Admin Required |
| GET | `/api/activity-logs` | Get activity logs | Admin Required |

## 🔐 Security Features

### Password Security
- Passwords hashed using **bcrypt** (computationally expensive, salt included)
- Minimum password requirements enforced
- Password strength indicator on registration

### Authentication
- **JWT access tokens** expire after 15 minutes (configurable)
- **Refresh tokens** allow seamless session renewal
- Tokens stored in **HTTP-only cookies** (not accessible via JavaScript)
- **CSRF tokens** protect against cross-site request forgery

### Protection Mechanisms
- **SQL Injection prevention** via SQLAlchemy ORM (parameterized queries)
- **Login attempt limiting** with account lockout after 5 failed attempts
- **Input validation** on both client and server side
- **Security headers** set on every response
- **Duplicate prevention** - unique email and username constraints

### HTTP Security Headers
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: SAMEORIGIN`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security` (production only)
- `Content-Security-Policy` with restricted source lists
- `Referrer-Policy: strict-origin-when-cross-origin`

## 🌐 Deployment

### Deploying to Render

1. **Push your code to GitHub**

2. **Create a new Web Service on Render**
   - Connect your GitHub repository
   - Choose **Python** as the environment
   - Set the **Build Command**:
     ```bash
     pip install -r requirements.txt
     ```
   - Set the **Start Command**:
     ```bash
     gunicorn -w 4 -b 0.0.0.0:8000 app:app
     ```

3. **Set Environment Variables**
   - Add all variables from your `.env` file in Render's dashboard
   - Make sure to set `FLASK_ENV=production`
   - Use Render's **PostgreSQL** add-on for the database

4. **Create Database Tables**
   ```bash
   # In Render's shell
   python create_db.py
   ```

### Deploying to Railway

1. **Push your code to GitHub**

2. **Create a new project on Railway**
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository

3. **Add PostgreSQL Plugin**
   - Click "New" → "Database" → "Add PostgreSQL"
   - Railway automatically provides the `DATABASE_URL`

4. **Configure Environment Variables**
   - Add the remaining variables from your `.env` file
   - Set `FLASK_ENV=production`

5. **Set Start Command**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

## 🧪 Testing the Application

### Manual Testing Steps

1. **Registration**
   - Navigate to `/register`
   - Create a new account with valid credentials
   - Verify password strength indicator works
   - Try registering with an existing email (should fail)

2. **Login**
   - Navigate to `/login`
   - Log in with your credentials
   - Test "Remember Me" functionality
   - Try 5 failed logins (account should lock)

3. **Dashboard**
   - View your profile information
   - Check security status indicators
   - Click "Logout"

4. **Admin Panel**
   - Log in as admin (`admin` / `Admin@123456`)
   - Navigate to `/admin`
   - View user management table
   - Toggle user status and change roles
   - Check activity logs

5. **Session Management**
   - Wait for token to expire (or reduce expiration time in `.env`)
   - Verify auto-refresh mechanism works
   - Test logout and verify tokens are cleared

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key | Required |
| `FLASK_ENV` | Environment (development/production) | `development` |
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `JWT_SECRET_KEY` | JWT signing key | Required |
| `JWT_ACCESS_TOKEN_EXPIRES` | Access token lifetime (seconds) | `900` (15 min) |
| `JWT_REFRESH_TOKEN_EXPIRES` | Refresh token lifetime (seconds) | `2592000` (30 days) |
| `MAX_LOGIN_ATTEMPTS` | Failed attempts before lockout | `5` |
| `LOGIN_LOCKOUT_TIME` | Lockout duration (seconds) | `300` (5 min) |

### PostgreSQL Connection Strings

```env
# Local PostgreSQL
DATABASE_URL=postgresql://postgres:password@localhost:5432/auth_system

# Remote PostgreSQL (Render/Railway)
DATABASE_URL=postgresql://user:password@host:port/database
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Flask Security documentation
- JWT Extended documentation
- Bootstrap 5 documentation
- SQLAlchemy ORM documentation

---

**Built with ❤️ using Flask and Python**
