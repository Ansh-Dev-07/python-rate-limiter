# Python Rate Limiter

[![CI](https://github.com/Ansh-Dev-07/python-rate-limiter/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ansh-Dev-07/python-rate-limiter/actions/workflows/ci.yml)

A production-oriented **Token Bucket Rate Limiter** implemented in Python, built incrementally from a simple in-memory algorithm into a reusable, well-tested package with a FastAPI HTTP interface, Redis backend, Docker-based deployment, and automated CI pipeline using GitHub Actions. This project documents the engineering journey of designing, testing, packaging, and improving a backend component through modern software engineering practices.

**Latest Release:** v1.1.0

---

## Why this project?

Most tutorials focus on writing code that works.
This project focuses on **building software the way it evolves in the real world**.
Each release introduces a single engineering milestone instead of implementing everything at once.
The repository demonstrates the progression from:
* A basic Token Bucket algorithm
* Multi-user request handling
* Thread-safe concurrency
* Automated testing
* Python package organization
* FastAPI integration
* Redis-backed storage
* Backend abstraction
* Docker-based deployment
* Automated CI checks using GitHub Actions
* Multi-version Python testing
* Automated linting and formatting checks
* Docker image build verification
Every version remains available through GitHub Releases, allowing the evolution of the project to be explored step by step.

---

## Features

### Core Features

* ✅ Token Bucket rate limiting algorithm
* ✅ Configurable capacity and refill rate
* ✅ Lazy token refill
* ✅ Independent buckets for multiple users
* ✅ Thread-safe implementation
* ✅ Automated unit and integration tests
* ✅ Reusable Python package
* ✅ Installable using `pip`
* ✅ FastAPI HTTP interface
* ✅ Redis backend
* ✅ Pluggable backend abstraction
* ✅ Atomic Redis operations using Lua
* ✅ Redis server-side time
* ✅ Redis TTL-based bucket cleanup
* ✅ GitHub Actions CI pipeline
* ✅ Automated testing across Python 3.10–3.13
* ✅ Ruff linting and formatting checks
* ✅ Automated Docker image build verification
* ✅ Monotonic-clock-based token refill for in-memory rate limiting
* ✅ Injectable clock for deterministic testing
* ✅ Dynamic Redis bucket TTL based on full refill duration
* ✅ API validation for empty and whitespace-only user identifiers
* ✅ HTTP 503 responses for Redis connection errors and timeouts
* ✅ Docker Compose Redis health check and API startup dependency
* ✅ Structured rate-limit results containing allowed status, remaining tokens, and retry information
* ✅ IETF RateLimit header fields (`RateLimit-Policy` and `RateLimit`)
* ✅ `Retry-After` header for rate-limited requests
* ✅ Accurate retry timing rounded up to the next whole second
* ✅ Explicit API response models for successful and rate-limited requests
* ✅ HTTP 429 responses with structured rate-limit information

### Current Scope

* In-memory and Redis-backed storage
* Pluggable rate limiter backend architecture
* Thread-safe in-memory rate limiting
* Atomic Redis-backed request processing using Lua
* Monotonic-clock-based token refill in the in-memory backend
* Redis server-side time for refill calculations
* Dynamic Redis TTL-based cleanup of inactive buckets
* Deterministic token bucket testing through an injectable clock
* Automated unit, API, and Redis integration tests
* FastAPI-based HTTP API with user identifier validation
* HTTP 429 responses for rate-limited requests
* HTTP 422 responses for invalid request data
* HTTP 503 responses for Redis connection errors and timeouts
* Shared external rate-limit state through Redis
* Docker Compose deployment with Redis health checks
* Automated CI pipeline triggered by pushes and pull requests targeting `main`
* Python compatibility testing across Python 3.10–3.13
* Automated code quality checks using Ruff
* Docker image build verification through GitHub Actions
* Structured rate-limit results shared across the core limiter and backends
* IETF RateLimit header fields in successful and rate-limited API responses
* `Retry-After` header indicating when a rejected request can be retried
* Explicit Pydantic response models for API response contracts
* Documented HTTP response behavior for successful, rejected, and unavailable requests

---

## Installation

Clone the repository:

```bash
git clone https://github.com/Ansh-Dev-07/python-rate-limiter.git
cd python-rate-limiter
```

Install the project:

```bash
pip install .
```

For editable development installation:

```bash
pip install -e .
```
> **Redis note:** The project includes the Redis Python client as a project dependency. A running Redis server is required when using `RedisBackend` directly or running the Redis integration tests. The Docker Compose deployment starts Redis automatically.
> **Note:** Beginning with **v0.5.0**, the project is organized as a reusable Python package following standard Python packaging conventions.

---

## Quick Start

The core rate limiter can be used directly as a Python library.

```python
from ratelimiter import RateLimiter

# Create a rate limiter
limiter = RateLimiter(capacity=5, refill_rate=1)

# Simulate a request from a user
result = limiter.allow_request("Ansh")

if result.allowed:
    print("Request Allowed")
else:
    print("Rate Limit Exceeded")
    print(f"Retry after: {result.retry_after:.2f} seconds")

print(f"Remaining tokens: {result.remaining}")
```

Each user receives an independent token bucket, while the underlying token bucket implementation handles token consumption and refill.

The `allow_request()` method returns a `RateLimitResult` object containing:
* `allowed`: Whether the request was accepted.
* `remaining`: The number of tokens remaining in the user's bucket.
* `retry_after`: The number of seconds until the next request can be retried. This value is `None` when the request is allowed.

---

## Redis Backend

Beginning with **v0.7.0**, the project supports Redis as an alternative storage backend.
The rate limiter now uses a backend abstraction:

```text
RateLimiter
     ↓
RateLimiterBackend
     ↓
┌────┴────────────┐
↓                 ↓
InMemoryBackend  RedisBackend
                    ↓
                 Lua Script
                    ↓
                  Redis
```
The in-memory backend stores user buckets inside the Python process, while the Redis backend stores bucket state externally in Redis.
Each Redis-backed user bucket is stored using a Redis hash containing:

```text
ratelimiter:user:<user>
├── current_tokens
└── last_refill_time
```

The Redis backend performs the token refill, request decision, state update, and TTL refresh inside an atomic Lua script.
Redis server-side time is used for refill calculations. The bucket TTL is calculated dynamically using the bucket capacity and refill rate:

`max(1, ceil(capacity / refill_rate))`

This ensures that a bucket remains available long enough to refill completely before Redis expires it. Inactive buckets are automatically removed through Redis key expiration.
For the in-memory backend, token refill uses Python's monotonic clock. An injectable clock also allows deterministic testing without relying on real-time delays.
For a detailed explanation of the Redis architecture, data model, Lua script, server-side time, TTL behavior, and testing, see: `docs/REDIS_BACKEND.md`
The Docker Compose deployment configures the FastAPI application to use the Redis backend through environment-based Redis connection settings. The API service waits for Redis to become healthy before starting.

---

## FastAPI API

Beginning with **v0.6.0**, the rate limiter can also be accessed through a FastAPI HTTP interface.

### Start the API

From the project root:

```bash
uvicorn api.main:app --reload
```
> **Redis note:** The current FastAPI configuration uses `RedisBackend`. Ensure that a Redis server is running and that the Redis connection settings are configured before starting the API locally. Docker Compose handles the Redis service configuration automatically.

The API will start locally and can be accessed through:

```text
http://127.0.0.1:8000
```

FastAPI also provides interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

### Available Endpoints

#### Health Check

```http
GET /
```

Returns a simple response confirming that the API is running.

#### Allow Request

```http
POST /allow
```

Request body:

```json
{
  "user": "Ansh"
}
```

The endpoint passes the user identifier to the underlying `RateLimiter`.
If a token is available, the request is allowed.
If the user's bucket has no available tokens, the API responds with HTTP `429 Too Many Requests`.
The FastAPI layer is intentionally kept separate from the core rate-limiting implementation. The API handles HTTP concerns while `RateLimiter` delegates rate-limit processing to the configured backend. The **v1.0.0** deployment uses Redis for external rate-limit state and includes Redis startup health checks through Docker Compose.
The API validates user identifiers and rejects empty or whitespace-only values with HTTP `422 Unprocessable Entity`.
If Redis is unavailable or a connection timeout occurs, the API responds with HTTP `503 Service Unavailable` rather than exposing an unhandled server error.

### Response Behavior

The `/allow` endpoint supports the following HTTP responses:

#### HTTP 200 — Request Allowed

Returned when the user's token bucket has an available token.

Example response:

```json
{
    "user": "Ansh",
    "allowed": true,
    "remaining": 4.0
}
```

Response headers:

```http
RateLimit-Policy: default;q=5
RateLimit: default;a=4
```

#### HTTP 429 — Too Many Requests

Returned when the user's token bucket has no available tokens.

Example response:

```json
{
    "user": "Ansh",
    "allowed": false,
    "remaining": 0.0,
    "retry_after": 1
}
```

Response headers:

```http
RateLimit-Policy: default;q=5
RateLimit: default;a=0
Retry-After: 1
```

The `Retry-After` header indicates the minimum number of whole seconds the client should wait before retrying. The value is rounded up to avoid suggesting a retry earlier than the calculated refill time.

#### HTTP 422 — Validation Error

Returned when the request body contains an invalid user identifier, such as an empty or whitespace-only string.

#### HTTP 503 — Service Unavailable

Returned when Redis connection errors or connection timeouts prevent the API from processing the request.

### Rate Limit Headers

| Header | Description |
|---|---|
| `RateLimit-Policy` | Describes the configured rate-limit capacity. |
| `RateLimit` | Indicates the currently available quota, rounded down to a whole number. |
| `Retry-After` | Indicates how many whole seconds the client should wait before retrying a rejected request. |

The examples above use a configured capacity of 5 tokens. Actual quota and retry values depend on the user's current bucket state and the configured refill rate.

The `RateLimit-Policy` and `RateLimit` headers are included in both successful and rate-limited responses. The `Retry-After` header is included in HTTP 429 responses.

The `RateLimit-Policy` and `RateLimit` field formats follow the IETF HTTPAPI Working Group's RateLimit header fields Internet-Draft. The specification is currently a work in progress.

---

## Running the Test Suite

Execute all automated tests using:

```bash
python -m unittest discover
```

The current test suite contains **33 automated tests** covering the core rate limiter, FastAPI API, and Redis backend.
Expected result:

```text
Ran 33 tests in XX.XXXs

OK
```
Execute Redis automated tests using:

```bash
python -m unittest tests.test_redis_backend
```

The current test suite contains **8 tests**.

Expected results:

```text
Ran 8 tests

OK
```

All tests should pass successfully before introducing new features or refactoring existing code.
For more detailed output:

```bash
python -m unittest discover -v
```

---

## Docker Deployment

Beginning with **v0.8.0**, the project can be run as a containerized application using Docker Compose.
The Docker deployment runs:
* FastAPI application
* Redis 7
The two services communicate through the Docker Compose network, and the FastAPI application uses the Redis backend.
The Redis service includes a health check using `redis-cli ping`. Docker Compose waits for Redis to become healthy before starting the FastAPI service.
This ensures startup ordering, but does not provide automatic Redis reconnection or application-level recovery if Redis becomes unavailable after startup.

### Start the Application

Build the containers:

```bash
docker compose build
```
### Start the services:

```bash
docker compose up -d
```

### Check the running containers:

```bash
docker compose ps
```

### Access the Application

```bash
http://localhost:8000
```

### Stop the services:

```bash
docker compose down
```

For detailed Docker architecture, configuration, networking, testing, and deployment information, see: `docs/DOCKER.md`

---

## Continuous Integration

The project uses **GitHub Actions** to automatically verify changes through a CI pipeline.
The workflow is defined in `.github/workflows/ci.yml` and runs on:
* Pushes to the `main` branch.
* Pull requests targeting the `main` branch.

### CI Pipeline

The workflow contains three jobs:

| Job | Responsibility |
|---|---|
| `test` | Runs the automated test suite across Python 3.10, 3.11, 3.12, and 3.13, using Redis 7 as a service. |
| `lint` | Runs Ruff linting and formatting checks. |
| `docker-build` | Builds the Docker image after both testing and linting succeed. |

The Docker build job depends on the successful completion of the `test` and `lint` jobs.
The workflow verifies the Docker image using the local CI tag:

`python-rate-limiter:ci`

The pipeline provides automated validation of application behavior, code quality, and Docker image build compatibility.
**Note:** This implementation provides Continuous Integration (CI). It does not automatically deploy the application or publish Docker images to a registry.

---

## Project Structure

```text
python-rate-limiter/
│
├── ratelimiter/
│   ├── __init__.py
│   ├── rate_limiter.py
│   ├── result.py
│   ├── token_bucket.py
│   └── backends/
│       ├── __init__.py
│       ├── base.py
│       ├── in_memory.py
│       └── redis_backend.py
│
├── api/
│   ├── __init__.py
│   └── main.py
│
├── tests/
│   ├── __init__.py
│   ├── test_rate_limiter.py
│   ├── test_token_bucket.py
│   ├── test_api.py
│   └── test_redis_backend.py
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── TOKEN_BUCKET.md
│   ├── DESIGN_DECISIONS.md
│   ├── TESTING.md
│   ├── REDIS_BACKEND.md
│   ├── CI_CD.md
│   └── DOCKER.md
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── README.md
├── CHANGELOG.md
├── PROJECT_TIMELINE.md
├── pyproject.toml
├── LICENSE
└── .gitignore
```

### File Overview

| File / Directory              | Purpose                                                                                      |
|-------------------------------|----------------------------------------------------------------------------------------------|
| `ratelimiter/`                | Core Python package containing the rate-limiting implementation.                             |
| `ratelimiter/backends/`       | Backend abstraction and storage implementations for the rate limiter.                        |
| `api/`                        | FastAPI application layer exposing the rate limiter through HTTP endpoints.                  |
| `tests/`                      | Automated test suite for the core package, FastAPI API, and Redis backend.                   |
| `tests/test_redis_backend.py` | Integration tests for Redis-backed rate limiting.                                            |
| `docs/`                       | Detailed project documentation.                                                              |
| `pyproject.toml`              | Python package configuration and project metadata.                                           |
| `README.md`                   | Project overview, installation, usage, and API quick start.                                  |
| `CHANGELOG.md`                | Version history and notable changes.                                                         |
| `PROJECT_TIMELINE.md`         | Long-term roadmap and engineering milestones.                                                |
| `LICENSE`                     | MIT License.                                                                                 |
| `.gitignore`                  | Prevents unnecessary files from being committed to Git.                                      |
| `Dockerfile`                  | Defines the container image for the FastAPI application.                                     |
| `docker-compose.yml`          | Defines the FastAPI and Redis services and their Docker networking.                          |
| `.dockerignore`               | Excludes unnecessary and local development files from the Docker build context.              |
| `.github/workflows/ci.yml`    | GitHub Actions workflow for automated testing, linting, and Docker image build verification. |

---


## Current Limitations

The project supports in-memory and Redis-backed rate limiting, FastAPI integration, Docker-based deployment, and automated Continuous Integration.
The following capabilities are not included in **v1.1.0**:
* No automatic cleanup of inactive in-memory buckets
* No automatic Redis reconnection
* No application-level Redis failure recovery or fallback
* No dedicated Redis configuration management
* No authentication or TLS configuration layer for Redis
* No demonstrated multi-server deployment
* No persistent Redis volume in the Docker Compose configuration
* No Kubernetes deployment
* No automated application deployment
* No automated Continuous Delivery (CD)
* Container images are not published to a registry
* Package is not yet published to PyPI
These capabilities may be considered for future releases as the project evolves.


---

## Roadmap

The project continues to evolve through incremental releases.

| Version | Milestone                               | Status        |
| ------- | --------------------------------------- | ------------- |
| v0.1.0  | Core Token Bucket                       | ✅ Completed |
| v0.2.0  | Multi-User Rate Limiter                 | ✅ Completed |
| v0.3.0  | Thread-Safe Rate Limiter                | ✅ Completed |
| v0.4.0  | Testing & Quality                       | ✅ Completed |
| v0.5.0  | Packaging & Project Structure           | ✅ Completed |
| v0.6.0  | FastAPI Integration                     | ✅ Completed |
| v0.7.0  | Redis Backend & Backend Abstraction     | ✅ Completed |
| v0.8.0  | Docker                                  | ✅ Completed |
| v0.9.0  | Continuous Integration (GitHub Actions) | ✅ Completed |
| v1.0.0  | Stability & Reliability Improvements    | ✅ Completed |
| v1.1.0  | API Improvements                        | ✅ Completed |

---

## Documentation

Detailed documentation is available in the `docs/` directory.

| Document                   | Description                                                                                                                     |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `docs/ARCHITECTURE.md`     | Software architecture, package structure, request flow, concurrency, and API integration.                                       |
| `docs/TOKEN_BUCKET.md`     | In-depth explanation of the Token Bucket algorithm and rate-limiting concepts.                                                  |
| `docs/DESIGN_DECISIONS.md` | Engineering decisions, alternatives, trade-offs, and implementation rationale.                                                  |
| `docs/TESTING.md`          | Testing strategy, test structure, current coverage, and future testing roadmap.                                                 |
| `CHANGELOG.md`             | Complete release history.                                                                                                       |
| `PROJECT_TIMELINE.md`      | Project roadmap and engineering milestones.                                                                                     |
| `docs/REDIS_BACKEND.md`    | Redis backend architecture, data model, Lua processing, server-side time, TTL, and testing.                                     |
| `docs/DOCKER.md`           | Docker architecture, containerization, Compose configuration, networking, and deployment instructions.                          |
| `docs/CI_CD.md`            | Documents the GitHub Actions CI workflow, automated testing, linting, Docker build verification, and future CI/CD improvements. |

> For the complete release history, see **CHANGELOG.md**.

---

## Author

**Ansh Soni**

GitHub: https://github.com/Ansh-Dev-07

---

## License

This project is licensed under the MIT License.
See the `LICENSE` file for more information.

---

## Support the Project

If you find this project helpful, consider giving it a ⭐ on GitHub.
Feedback, suggestions, and contributions are always welcome.