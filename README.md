# SmartBiz – Business Data Automation Platform

SmartBiz is a Python-based business data automation and analytics platform designed to help small businesses manage, process, validate, and analyze their business data through REST APIs and an interactive dashboard.

The platform combines customer management, spreadsheet processing, data quality analysis, sales and inventory analytics, authentication, and business intelligence in one application.

## Key Features

### 1. Customer Management
- Create and retrieve customer records.
- Validate customer names, email addresses, and Indian mobile numbers.
- Detect duplicate email addresses.
- Store customer information in PostgreSQL.
- Protect customer APIs using JWT authentication.

### 2. Spreadsheet Processing
- Upload CSV and Excel files.
- Process spreadsheet data using Pandas.
- Detect missing values and duplicate records.
- Identify invalid email addresses.
- Validate uploaded file formats and sizes.
- Require authentication for spreadsheet operations.

### 3. Data Quality Analysis
- Generate spreadsheet overview reports.
- Identify missing values.
- Detect duplicate records.
- Identify invalid email addresses.
- Calculate a weighted data quality score.

### 4. Advanced Data Cleaning and Excel Export
- Configure whitespace cleaning.
- Remove duplicate records.
- Handle missing values.
- Export cleaned data into Excel format.
- Preserve original spreadsheet data during processing.

### 5. Data Comparison and Audit Logs
- Compare original and cleaned spreadsheet data.
- Track original and cleaned row counts.
- Identify removed rows.
- Count modified cells.
- Record spreadsheet cleaning operations.
- Store audit history in PostgreSQL.
- Retrieve audit records through protected APIs.

### 6. Sales Management
- Validate sales records and required columns.
- Calculate sales revenue.
- Generate sales summaries.
- Calculate total orders and quantity sold.
- Calculate total revenue and average order value.

### 7. Inventory Management
- Validate inventory records.
- Calculate product inventory value.
- Identify products at or below their reorder levels.
- Generate inventory summaries.
- Calculate total products, stock quantity, and inventory value.
- Generate low-stock alerts.

### 8. Business Analytics Dashboard
- Combine sales and inventory analytics.
- Display total revenue and order counts.
- Display total quantity sold.
- Calculate total inventory value.
- Identify top-selling products.
- Display low-stock alerts.
- Provide an interactive dashboard using HTML, CSS, and JavaScript.
- Support dark and light appearance modes.

### 9. Authentication and Security
- Register users using email and password.
- Authenticate users through login.
- Hash passwords using Argon2.
- Generate and validate JSON Web Tokens (JWT).
- Provide a protected account endpoint.
- Protect business APIs using bearer-token authentication.
- Support login, registration, and logout through the dashboard.

### 10. Analytics History
- Save generated business analytics reports in PostgreSQL.
- Associate saved reports with individual users.
- Retrieve the latest saved analytics report.
- Ensure users can access only their own saved analytics.
- Restore saved analytics when users log in again.

### 11. Database Health Monitoring
- Provide a dedicated health-check endpoint.
- Execute a database connectivity query using SQLAlchemy.
- Return HTTP 200 when the database is connected.
- Return HTTP 503 when the database connection fails.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API framework |
| PostgreSQL | Relational database |
| SQLAlchemy | Database ORM |
| Pydantic | Data validation |
| Pandas | Data processing and analysis |
| OpenPyXL | Excel file processing |
| PyJWT | JWT authentication |
| pwdlib | Password hashing interface |
| Argon2 | Password hashing algorithm |
| Pytest | Automated testing |
| HTTPX | API testing |
| Uvicorn | ASGI application server |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Dashboard interactions |

## Project Structure

```text
SmartBiz/
│
├── app/
│   ├── api/
│   │   ├── analytics.py
│   │   ├── audit.py
│   │   ├── auth.py
│   │   ├── customer.py
│   │   ├── inventory.py
│   │   ├── sales.py
│   │   └── spreadsheet.py
│   │
│   ├── models/
│   │   ├── analytics_history_db.py
│   │   ├── audit_log_db.py
│   │   ├── customer.py
│   │   ├── customer_db.py
│   │   ├── user.py
│   │   └── user_db.py
│   │
│   ├── services/
│   │   ├── analytics_service.py
│   │   ├── audit_log_service.py
│   │   ├── auth_service.py
│   │   ├── customer_service.py
│   │   ├── data_cleaning_service.py
│   │   ├── data_comparison_service.py
│   │   ├── data_quality_service.py
│   │   ├── excel_export_service.py
│   │   ├── inventory_service.py
│   │   ├── sales_service.py
│   │   └── spreadsheet_service.py
│   │
│   ├── static/
│   │   └── index.html
│   │
│   ├── utils/
│   │   └── auth.py
│   │
│   ├── database.py
│   ├── init_db.py
│   └── main.py
│
├── tests/
├── data/
├── reports/
├── docs/
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/RamanaUsha/SmartBiz.git
cd SmartBiz
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/smartbiz_db

JWT_SECRET_KEY=YOUR_GENERATED_SECRET
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure JWT secret using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copy the generated value into `JWT_SECRET_KEY`.

Replace `YOUR_PASSWORD` with your PostgreSQL password.

Create a PostgreSQL database named `smartbiz_db` if it does not already exist.

**Security considerations:**
- Never commit the `.env` file.
- Never expose database passwords or JWT secrets.
- Use a strong, randomly generated JWT secret.
- Keep production credentials separate from development credentials.

### 5. Initialize the Database

After configuring PostgreSQL and environment variables, initialize the database tables:

```powershell
python -m app.init_db
```

This creates the application's database tables.

### 6. Start the Application

Run the application in development mode:

```powershell
uvicorn app.main:app --reload
```

## Application URLs

| Resource | URL |
|---|---|
| API Root | http://127.0.0.1:8000/ |
| Health Check | http://127.0.0.1:8000/health |
| Interactive API Documentation | http://127.0.0.1:8000/docs |
| Business Dashboard | http://127.0.0.1:8000/dashboard |

## API Documentation

FastAPI automatically generates interactive API documentation.

Open:

http://127.0.0.1:8000/docs

Use Swagger UI to explore endpoints, submit requests, and test API responses.

### Authentication APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Authenticate and receive a JWT |
| GET | `/auth/me` | Retrieve authenticated user information |

### Business APIs

All business endpoints listed below require a valid bearer token.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/customers/` | Create a customer |
| GET | `/customers/` | Retrieve customers |
| POST | `/spreadsheets/upload` | Upload and analyze a spreadsheet |
| POST | `/spreadsheets/clean-and-download` | Clean and export a spreadsheet |
| GET | `/audit-logs` | Retrieve spreadsheet audit history |
| POST | `/sales/analyze` | Analyze sales records |
| POST | `/inventory/analyze` | Analyze inventory records |
| POST | `/analytics/business-overview` | Generate combined business analytics |
| GET | `/analytics/latest` | Retrieve the latest saved analytics |

### Health Monitoring API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check application and database connectivity |

The health endpoint executes a lightweight database query to verify connectivity.

Example successful response:

```json
{
  "status": "healthy",
  "database": "connected"
}
```

If the database is unavailable, the endpoint returns HTTP 503.

## Authentication Workflow

1. Register a new user through `POST /auth/register`.
2. Log in through `POST /auth/login`.
3. Receive a JWT access token.
4. Include the token in protected API requests.

Example authorization header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

5. Access the authenticated account endpoint through `GET /auth/me`.

Access tokens expire according to the configured `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` value.

The dashboard keeps the access token in memory. Refreshing the page requires logging in again.

## Business Analytics Dashboard

The dashboard provides a visual interface for analyzing business data.

### Dashboard Capabilities

- User registration and login.
- Sales and inventory data analysis.
- Business performance metrics.
- Revenue and order summaries.
- Inventory valuation.
- Top-selling product analysis.
- Low-stock alerts.
- Saved analytics retrieval.
- Account-specific analytics history.
- Dark and light themes.

### Running the Dashboard

Start the FastAPI application:

```powershell
uvicorn app.main:app --reload
```

Open the dashboard:

http://127.0.0.1:8000/dashboard

The dashboard can be used to explore business analytics and test different sample data scenarios.

## Automated Testing

SmartBiz uses Pytest for automated API and application testing.

Run the complete test suite:

```powershell
pytest -v
```

### Latest Verified Test Results

| Metric | Result |
|---|---:|
| Total tests | 95 |
| Passed | 95 |
| Failed | 0 |
| Warnings | 1 |

All 95 tests passed during the latest verified full test run.

A non-blocking Starlette deprecation warning related to HTTPX and TestClient was observed.

## Production Readiness and Deployment

The application currently supports local development with FastAPI, PostgreSQL, and Uvicorn.

Before production deployment, the following improvements should be addressed:

- Configure production environment variables and secrets.
- Run the application without development reload mode.
- Configure HTTPS through an appropriate reverse proxy or hosting platform.
- Use a production-ready PostgreSQL instance.
- Introduce database migration management.
- Configure appropriate logging and monitoring.
- Add API rate limiting and additional security controls.
- Configure backups and recovery procedures.

Production deployment has not yet been completed.

## Development Roadmap

| Milestone | Description | Status |
|---|---|---|
| 1 | Customer API and database | Completed |
| 2 | Spreadsheet reading and cleaning | Completed |
| 3 | Data quality reporting | Completed |
| 4 | Spreadsheet upload API | Completed |
| 5 | Advanced cleaning and Excel export | Completed |
| 6 | Data comparison and audit logs | Completed |
| 7 | Sales and inventory processing | Completed |
| 8 | Business analytics and dashboard | Completed |
| 9 | Authentication and security improvements | Completed |
| 10 | Deployment, documentation, and portfolio preparation | In Progress |

## Future Improvements

- Role-based access control.
- Password reset and account recovery.
- API rate limiting.
- Additional dashboard visualizations.
- Docker-based deployment.
- Production deployment and monitoring.
- Database migration management.
- Expanded business reporting capabilities.

## Project Status

SmartBiz has completed nine major development milestones and is progressing through its final deployment and portfolio-readiness milestone.

The platform currently integrates customer management, spreadsheet automation, data quality analysis, sales and inventory processing, business analytics, user authentication, analytics history, and database health monitoring.

## Author

**Python Automation & Backend Development Portfolio Project**

GitHub Repository:

https://github.com/RamanaUsha/SmartBiz
