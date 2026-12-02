# Enterprise Operations API

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-3NF%20Schema-E67E22?logo=mysql&logoColor=white)
![JWT Auth](https://img.shields.io/badge/JWT-RBAC%20Secured-000000?logo=jsonwebtokens&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-3%20Passed-0A9EDC?logo=pytest&logoColor=white)
![Swagger UI](https://img.shields.io/badge/Swagger%20UI-Verified-85EA2D?logo=swagger&logoColor=black)

A modular RESTful backend built with **FastAPI**, **SQLAlchemy ORM**, and **MySQL** to manage internal enterprise operations across departments, employees, projects, and operational tasks.

## Key Features
- **Modular Architecture:** Separated into configuration, database session management, ORM models, Pydantic v2 validation schemas, JWT security dependencies, and domain-specific routers.
- **Relational Database (3NF):** Normalized MySQL schema linking `departments`, `employees`, `projects`, and `tasks` with foreign key constraints and cascade rules.
- **JWT Authentication & RBAC:** OAuth2 password flow with `bcrypt` password hashing and role-based access control (`admin` vs. `employee`).
- **Operational Analytics:** Real-time summary endpoint (`GET /api/v1/tasks/overview`) computing active projects, high-priority pending tasks, and task completion rates.
- **Automated Testing:** Pytest suite verifying authentication guards and end-to-end CRUD workflows.

## Tech Stack
- **Backend:** Python 3.12, FastAPI, Uvicorn, Pydantic v2
- **Database:** MySQL, SQLAlchemy, PyMySQL
- **Security:** Python-JOSE (JWT), Passlib (Bcrypt)
- **Testing & VCS:** Pytest, HTTPX, Git, GitHub

## Database Schema (3NF)
The relational schema is defined in [`sql/schema.sql`](sql/schema.sql):
- **Departments (`1`) → Employees (`N`)**
- **Departments (`1`) → Projects (`N`)**
- **Projects (`1`) → Tasks (`N`)**
- **Employees (`1`) → Tasks (`N`)**

## API Endpoints (`/api/v1`)

| Module | Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Health** | `GET` | `/` | Public | Service health check |
| **Auth** | `POST` | `/api/v1/auth/register` | Public | Register a new employee |
| **Auth** | `POST` | `/api/v1/auth/login` | Public | Authenticate and receive JWT token |
| **Auth** | `GET` | `/api/v1/auth/me` | Authenticated | Get current logged-in employee profile |
| **Departments** | `POST` | `/api/v1/departments/` | Admin | Create a new department |
| **Departments** | `GET` | `/api/v1/departments/` | Authenticated | List all departments |
| **Employees** | `GET` | `/api/v1/employees/` | Authenticated | List employees (filter by `department_id`) |
| **Employees** | `PATCH` | `/api/v1/employees/{id}` | Admin | Update employee role, status, or department |
| **Projects** | `POST` | `/api/v1/projects/` | Admin | Create a new enterprise project |
| **Projects** | `GET` | `/api/v1/projects/` | Authenticated | List projects (filter by `status_filter`) |
| **Tasks** | `POST` | `/api/v1/tasks/` | Authenticated | Create and assign an operational task |
| **Tasks** | `GET` | `/api/v1/tasks/` | Authenticated | Filter tasks by `status_filter`, `priority`, or `project_id` |
| **Tasks** | `PATCH` | `/api/v1/tasks/{id}` | Authenticated | Update task status, priority, or assignee |
| **Analytics** | `GET` | `/api/v1/tasks/overview` | Authenticated | Get enterprise task completion & workload metrics |

## Local Setup & Execution

1. **Clone the repository**
   ```bash
   git clone [https://github.com/Vedant0909VM/Enterprise-Operations-Api.git](https://github.com/Vedant0909VM/Enterprise-Operations-Api.git)
   cd Enterprise-Operations-Api
   ```

2. **Create and activate a virtual environment**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   Copy `.env.example` to `.env` and update your MySQL credentials:
   ```env
   DATABASE_URL=mysql+pymysql://ops_admin:OpsPass2026@localhost:3306/enterprise_ops_db
   SECRET_KEY=your_secret_key
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=60
   ```

4. **Initialize MySQL database**
   Execute [`sql/schema.sql`](sql/schema.sql) in MySQL Workbench or MySQL CLI.

5. **Run the API server**
   ```powershell
   uvicorn app.main:app --reload --reload-dir app
   ```
   Access interactive Swagger UI at `http://127.0.0.1:8000/docs`.

6. **Run automated tests**
   ```powershell
   pytest -v
   ```

## Architecture & Verification Screenshots

### 1. Relational Database Schema (ER Diagram)
![ER Diagram](docs/er_diagram.png)

### 2. JWT Authentication (`POST /api/v1/auth/login`)
![JWT Authentication](docs/swagger_auth.png)

### 3. Relational Resource Creation (`201 Created`)
![Resource Creation](docs/swagger_crud.png)

### 4. Operational Analytics Overview (`GET /api/v1/tasks/overview`)
![Operations Overview](docs/swagger_overview.png)
