# URL Shortener

A lightweight URL shortening service built with **FastAPI** and **PostgreSQL**. Create short links using custom aliases or automatically generated Base62 codes, with support for both authenticated and anonymous users.

## Features

- **URL shortening** — Convert long URLs into short, shareable links.
- **Custom aliases** — Choose a memorable alias for your short link.
- **Auto-generated aliases** — Generate aliases using Base62 encoding and a database-backed counter.
- **Optional authentication** — Create links as an authenticated user or anonymously.
- **User authentication** — User registration and login with JWT access tokens.
- **URL redirection** — Automatically redirect short links to their original destinations.
- **PostgreSQL** — Persistent storage for users and shortened URLs.
- **Async database operations** — Asynchronous database access using SQLAlchemy.
- **Database migrations** — Schema management using Alembic.

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy 2.x (Async)
- Alembic
- Pydantic
- JWT
- Base62

## API Endpoints

### Authentication

| Method | Endpoint          | Description                    |
| ------ | ----------------- | ------------------------------ |
| `POST` | `/users/register` | Register a new user            |
| `POST` | `/users/login`    | Authenticate and obtain tokens |

### URLs

| Method | Endpoint      | Description                  |
| ------ | ------------- | ---------------------------- |
| `POST` | `/urls/short` | Create a shortened URL       |
| `GET`  | `/{alias}`    | Redirect to the original URL |

## Creating a Short Link

### Request

`POST /urls/short`

#### Custom alias

```json
{
  "long_url": "https://www.python.org/",
  "alias": "pyjobs"
}
```

#### Auto-generated alias

```json
{
  "long_url": "https://www.python.org/"
}
```

Authentication is optional for URL creation. Requests with a valid access token associate the link with the authenticated user. Requests without a token create anonymous links.

### Response

```json
{
  "message": "Short link successfully created.",
  "short_url": "https://your-domain.com/pyjobs"
}
```

The alias can be custom or automatically generated.

## Redirecting

Access the generated short link:

```http
GET /pyjobs
```

The service looks up the alias and redirects the client to the original URL.

- Existing alias → HTTP redirect
- Unknown alias → `404 Not Found`

## Local Development

### Prerequisites

- Python 3.13+
- PostgreSQL
- [uv](https://docs.astral.sh/uv/)

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/url-shortner.git
cd url-shortner
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root and configure the required application settings.

Example configuration (adjust the variable names to match your settings module):

```env
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/url_shortener
BASE_URL=http://127.0.0.1:8000
SECRET_KEY=your-secret-key
```

### 4. Apply database migrations

```bash
uv run alembic upgrade head
```

### 5. Run the development server

```bash
uv run fastapi dev
```

Or run using Uvicorn:

```bash
uv run uvicorn config.main:app --reload
```

Adjust the application import path if your entry point differs.

The API will be available locally at:

```text
http://127.0.0.1:8000
```

## API Documentation

FastAPI provides interactive API documentation:

- Swagger UI: `/docs`
- ReDoc: `/redoc`

Use the documentation interface to explore endpoints and send requests.

## Project Status

**Version:** v1 — Core functionality implemented

The current version focuses on authentication, URL creation, custom and generated aliases, persistence, and redirection.

Future enhancements may include link analytics, click tracking, rate limiting, expiration, and link management.

## License

Choose and add a license before making the repository public.
