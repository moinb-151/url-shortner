# URL Shortener

A lightweight URL shortening service built with **FastAPI** and **PostgreSQL**. It allows users to create, manage, and track shortened URLs through authenticated REST APIs.

## Features

- User registration and authentication using JWT.
- Create shortened URLs with custom aliases.
- Redirect short URLs to their original destinations.
- Track URL click counts.
- Activate and deactivate shortened URLs.
- View, update, and delete URLs.
- User-specific URL management.
- Paginated URL listing.
- User-specific analytics overview.
- Protected endpoints with ownership-based authorization.
- Asynchronous database operations using SQLAlchemy.
- Database migrations using Alembic.
- Containerized deployment using Docker.

## Tech Stack

| Category            | Technology              |
| ------------------- | ----------------------- |
| Language            | Python                  |
| Backend             | FastAPI                 |
| Database            | PostgreSQL              |
| ORM                 | SQLAlchemy (Async)      |
| Database Migrations | Alembic                 |
| Data Validation     | Pydantic                |
| Authentication      | JWT                     |
| ASGI Server         | Uvicorn                 |
| Containerization    | Docker & Docker Compose |
| Reverse Proxy       | Nginx                   |
| Deployment          | Linux VPS               |

## API Endpoints

### Authentication

| Method | Endpoint                 | Description         | Authentication |
| ------ | ------------------------ | ------------------- | -------------- |
| POST   | `/api/v1/users/register` | Register a user     | No             |
| POST   | `/api/v1/users/login`    | Authenticate a user | No             |

### URL Management

| Method | Endpoint                       | Description                      | Authentication |
| ------ | ------------------------------ | -------------------------------- | -------------- |
| POST   | `/api/v1/urls`                 | Create a shortened URL           | Yes            |
| GET    | `/api/v1/urls`                 | List user's URLs with pagination | Yes            |
| GET    | `/api/v1/urls/{url_id}`        | Retrieve URL details             | Yes            |
| PATCH  | `/api/v1/urls/{url_id}`        | Update a URL                     | Yes            |
| DELETE | `/api/v1/urls/{url_id}`        | Delete a URL                     | Yes            |
| PATCH  | `/api/v1/urls/{url_id}/status` | Activate or deactivate a URL     | Yes            |

### Redirection

| Method | Endpoint   | Description                  | Authentication |
| ------ | ---------- | ---------------------------- | -------------- |
| GET    | `/{alias}` | Redirect to the original URL | No             |

### Analytics

| Method | Endpoint                          | Description                                          | Authentication |
| ------ | --------------------------------- | ---------------------------------------------------- | -------------- |
| GET    | `/api/v1/urls/analytics/overview` | Retrieve the authenticated user's analytics overview | Yes            |

The analytics overview includes:

- Total URLs
- Active URLs
- Inactive URLs
- Total clicks

All user-specific URL operations and analytics are restricted to resources owned by the authenticated user.

## Project Structure

```text
url-shortner/
├── apps/
│   ├── urls/
│   │   ├── models.py
│   │   ├── routes.py
│   │   ├── schema.py
│   │   └── service.py
│   ├── users/
│   │   ├── dependencies.py
│   │   ├── models.py
│   │   ├── routes.py
│   │   ├── schema.py
│   │   ├── security.py
│   │   └── service.py
│   └── api/
│       └── v1/
│           └── router.py
├── config/
│   ├── config.py
│   ├── main.py
│   └── session.py
├── migrations/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── .env.example
├── alembic.ini
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

## Getting Started

### Prerequisites

- Python 3.13+
- PostgreSQL
- uv
- Git

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd url-shortner
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

```bash
cp .env.example .env
```

Configure the database connection, application settings, JWT configuration, and base URL.

### Environment Variables

| Variable            | Description                                    |
| ------------------- | ---------------------------------------------- |
| `DATABASE_URL`      | PostgreSQL connection URL                      |
| `TEST_DATABASE_URL` | PostgreSQL connection URL used for testing     |
| `SECRET_KEY`        | Secret key used for JWT authentication         |
| `BASE_URL`          | Base URL used to generate shortened URLs       |
| `ALLOWED_HOSTS`     | Comma-separated list of permitted hostnames    |
| `CORS_ORIGINS`      | Comma-separated list of permitted CORS origins |

Example `.env.example`:

```env
# Database
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/url_shortner
TEST_DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/url_shortner_test

# Security
SECRET_KEY=replace_with_a_secure_random_secret_key

# Application
BASE_URL=http://localhost:8000

# Allowed Hosts
ALLOWED_HOSTS=localhost,127.0.0.1

# CORS
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

**Important:**

- Replace example values with your own configuration.
- Generate a strong, random `SECRET_KEY`.
- Never commit `.env` or expose production credentials.
- Keep `.env.example` free of actual secrets.
- Use a separate database for testing.

### 4. Run database migrations

```bash
uv run alembic upgrade head
```

### 5. Start the development server

```bash
uv run uvicorn config.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

## API Documentation

FastAPI automatically generates interactive API documentation.

| Documentation  | Endpoint        |
| -------------- | --------------- |
| Swagger UI     | `/docs`         |
| ReDoc          | `/redoc`        |
| OpenAPI Schema | `/openapi.json` |

## Docker Deployment

The application is containerized using Docker and Docker Compose.

To build and start the services:

```bash
docker compose up -d --build
```

To view logs:

```bash
docker compose logs -f
```

To stop the services:

```bash
docker compose down
```

Database migrations should be applied before the application serves requests.

## Security and Authorization

- JWT-based authentication protects user-specific endpoints.
- Users can access and modify only their own URLs.
- Ownership checks are applied to URL detail, update, deletion, and status operations.
- Analytics are scoped to the authenticated user.
- Inactive URLs cannot be used for redirection.
- Click counts are incremented using an atomic database update to handle concurrent requests.
