# Student Management API

**A secure, role-based RESTful API for managing student records, built with FastAPI, SQLAlchemy, and SQLite.**




\


## Overview

The Student Management API is a backend application designed to manage student records through structured RESTful endpoints.

The system implements user authentication, JWT-based authorization, role-based access control, secure password hashing, request validation, and database operations.

It also includes automated testing to verify API functionality, authentication workflows, authorization rules, and pagination behavior.

## Key Features

- **Student Management:** Create, retrieve, update, and delete student records.
- **User Authentication:** Registration and login functionality.
- **JWT Security:** Token-based authentication with expiration.
- **Role-Based Access Control:** Separate permissions for administrators and students.
- **Password Security:** Password hashing using Argon2.
- **Input Validation:** Request validation using Pydantic.
- **Response Validation:** Structured API responses using response models.
- **Pagination:** Efficient retrieval of student records using `skip` and `limit`.
- **Database Integration:** SQLAlchemy ORM with SQLite.
- **Automated Testing:** Pytest-based test suite with 19 passing tests.
- **Environment Configuration:** Sensitive configuration loaded through environment variables.

## Technology Stack

| Category          | Technology    |
| ----------------- | ------------- |
| Language          | Python        |
| Backend Framework | FastAPI       |
| Database          | SQLite        |
| ORM               | SQLAlchemy    |
| Data Validation   | Pydantic      |
| Authentication    | JWT           |
| Password Hashing  | Argon2        |
| Testing           | Pytest        |
| HTTP Testing      | HTTPX         |
| Configuration     | python-dotenv |
| API Documentation | Swagger UI    |

## System Architecture

```text
             Client Application
                     |
                     v
              FastAPI Application
                     |
          +----------+----------+
          |                     |
          v                     v
    Authentication        API Endpoints
          |                     |
          v                     v
      JWT Security        Authorization
          |                     |
          +----------+----------+
                     |
                     v
              SQLAlchemy ORM
                     |
                     v
                SQLite DB
```

## Project Structure

```text
StudentManagementAPI/
│
├── main.py
├── models.py
├── database.py
├── students.db
├── .env
├── .gitignore
├── requirements.txt
│
└── tests/
    ├── conftest.py
    └── test_main.py
```

**Note:** Local database files and environment secrets are excluded from version control.

## API Endpoints

### Authentication

| Method | Endpoint    | Description                         |
| ------ | ----------- | ----------------------------------- |
| POST   | `/register` | Register a new user                 |
| POST   | `/login`    | Authenticate and generate JWT       |
| GET    | `/profile`  | Retrieve authenticated user profile |

### Student Management

| Method | Endpoint                 | Access              |
| ------ | ------------------------ | ------------------- |
| POST   | `/students/`             | Admin               |
| GET    | `/students/`             | Authenticated users |
| GET    | `/students/{student_id}` | Authenticated users |
| PUT    | `/students/{student_id}` | Admin               |
| DELETE | `/students/{student_id}` | Admin               |

### Administration

| Method | Endpoint           | Access |
| ------ | ------------------ | ------ |
| GET    | `/admin/dashboard` | Admin  |

## Authentication and Authorization

The application uses JSON Web Tokens (JWT) to authenticate users.

Authentication workflow:

1. A user registers with an email and password.
2. The password is hashed before database storage.
3. The user logs in with valid credentials.
4. The API generates a JWT access token.
5. The client includes the token in subsequent protected requests.
6. The API validates the token and checks the user's role.

**Authorization rules:**

- Administrators can create, update, and delete student records.
- Authenticated users can retrieve student records.
- Only administrators can access the administration dashboard.

## Pagination

The student listing endpoint supports pagination through query parameters.

Example:

```http
GET /students/?skip=0&limit=10
```

| Parameter | Description                         | Default |
| --------- | ----------------------------------- | ------- |
| skip      | Number of records to skip           | 0       |
| limit     | Maximum number of records to return | 10      |

The API validates pagination limits and prevents negative values.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd StudentManagementAPI
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secure_random_secret_key
```

Generate a secure secret key before running the application. Never commit `.env` to GitHub.

### 5. Start the Application

```bash
python -m uvicorn main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## API Documentation

FastAPI automatically generates interactive API documentation.

- **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

Use Swagger UI to explore endpoints, provide authentication tokens, and execute API requests.

## Testing

The project includes automated tests covering:

- Application availability
- User registration and login
- Invalid login credentials
- Student CRUD operations
- Role-based access restrictions
- Unauthenticated access restrictions
- Input validation
- Password validation
- Pagination

Run the test suite:

```bash
python -m pytest -v
```

**Latest verified result: 19 tests passed.**

## Security Considerations

- Passwords are never stored in plain text.
- Argon2 is used for password hashing.
- JWT access tokens have a configured expiration.
- Administrative operations require role-based authorization.
- Secret keys are loaded from environment variables.
- Sensitive local files are excluded through `.gitignore`.
- Input and response validation are implemented.

## Current Scope and Limitations

- SQLite is used for the current development database.
- The application currently uses a single local database configuration.
- Authenticated users can retrieve student records; per-student ownership filtering is not implemented.
- Production deployment and production database configuration are separate future enhancements.

## Future Enhancements

- PostgreSQL integration.
- Docker containerization.
- Cloud deployment.
- Database migrations using Alembic.
- API rate limiting.
- Advanced logging and monitoring.
- Role-based record ownership and access policies.
- CI/CD automation with GitHub Actions.

## Project Status

**Core implementation and automated testing completed.**

## Author

**Navtesh Deore**

GitHub: [https://github.com/navteshdeore19-lang](https://github.com/navteshdeore19-lang)

Portfolio: [https://navtesh-ai-lab.vercel.app](https://navtesh-ai-lab.vercel.app)

