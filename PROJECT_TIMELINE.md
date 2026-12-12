# Project Timeline

This document outlines the development roadmap for the **Python Rate Limiter** project.

The goal of this project is to build a production-oriented rate limiter incrementally while learning backend engineering, software architecture, concurrency, testing, packaging, deployment, and distributed systems.

---

# Project Roadmap

| Version    | Milestone                            | Status    |
|------------|--------------------------------------|-----------|
| ✅ v0.1.0 | Core Token Bucket Algorithm          | Completed |
| ✅ v0.2.0 | Multi-User Rate Limiter              | Completed |
| ✅ v0.3.0 | Thread-Safe Rate Limiter             | Completed |
| ✅ v0.4.0 | Testing & Quality                    | Completed |
| ✅ v0.5.0 | Packaging & Project Structure        | Completed |
| ✅ v0.6.0 | FastAPI Integration                  | Completed |
| ✅ v0.7.0 | Redis Backend                        | Completed |
| ✅ v0.8.0 | Docker                               | Completed |
| ✅ v0.9.0 | Continuous Integration               | Completed |
| ✅ v1.0.0 | Stability & Reliability Improvements | Completed |

---

# Release Details

## ✅ v0.1.0 — Core Token Bucket

### Objectives
- Understand the Token Bucket algorithm.
- Implement a basic in-memory token bucket.
- Support configurable capacity and refill rate.
- Implement lazy token refill.
- Validate constructor inputs.

### Outcome
Successfully implemented a working Token Bucket capable of allowing or rejecting requests based on available tokens.

---

## ✅ v0.2.0 — Multi-User Rate Limiter

### Objectives
- Introduce the `RateLimiter` class.
- Manage one token bucket per user.
- Implement lazy bucket creation.
- Improve object-oriented architecture.

### Outcome
Each user now has an independent token bucket, allowing separate rate limits while maintaining clean code organization.

---

## ✅ v0.3.0 — Thread-Safe Rate Limiter

### Objectives
- Make bucket creation thread-safe.
- Protect shared bucket state from race conditions.
- Make token consumption thread-safe.
- Support concurrent requests safely.

### Outcome
The project now supports concurrent access using `threading.Lock`. Shared resources are protected, race conditions are prevented, and each token bucket maintains its own synchronization.

### Concepts Learned
- Thread synchronization
- Race conditions
- Mutual exclusion
- Fine-grained locking
- Concurrent programming fundamentals

---

## ✅ v0.4.0 — Testing & Quality

### Objectives
- Introduce automated testing using Python's `unittest` framework.
- Replace manual verification with repeatable automated tests.
- Validate the behavior of both `RateLimiter` and `TokenBucket`.
- Organize tests separately from the implementation.

### Outcome
The project now includes automated unit tests that verify the core functionality of the rate limiter. Both the `RateLimiter` and `TokenBucket` classes are covered by dedicated test suites, improving confidence in future changes and reducing the risk of regressions.

### Features Implemented
- Automated unit testing using Python's `unittest`
- Dedicated `RateLimiter` test suite
- Dedicated `TokenBucket` test suite
- Constructor validation tests
- Request allowance and rejection tests
- Multi-user behavior verification
- Token refill verification

### Concepts Learned
- Unit testing
- Test automation
- Regression testing
- Test organization
- Software quality practices

---

## ✅ v0.5.0 — Packaging & Project Structure

### Objectives
- Refactor the project into a proper Python package.
- Organize the code into modules.
- Improve maintainability and scalability.
- Prepare the project for installation via `pip`.

### Key Learning Objectives
- Python packaging
- Project organization
- Module design

### Outcome
The project was successfully reorganized into a reusable Python package with a dedicated `ratelimiter/` package, modern packaging configuration through `pyproject.toml`, and separate directories for tests and documentation.
The package can now be installed locally using standard Python packaging tools.

---

## ✅ v0.6.0 — FastAPI Integration

### Objectives
- Expose the rate limiter through HTTP APIs.
- Integrate the existing `RateLimiter` package with FastAPI.
- Keep the core rate-limiting logic independent from the web framework.
- Build reusable API endpoints.
- Add API-level testing alongside the existing unit tests.

### Features Implemented
- Added FastAPI integration through the `api/` directory.
- Added `api/main.py` containing the FastAPI application.
- Added a root `GET /` endpoint.
- Added a `POST /allow` endpoint for processing rate-limit requests.
- Added dependency injection for the `RateLimiter` instance.
- Added HTTP `429` responses when the rate limit is exceeded.
- Added request validation for missing or invalid `user` values.
- Added `tests/test_api.py` for API integration testing.
- Added API tests for successful requests, rate-limit rejection, validation errors, and independent users.

### Outcome
The project now exposes the reusable rate limiter through a FastAPI-based HTTP layer while keeping the underlying `RateLimiter` and `TokenBucket` components independent from the web framework.
The v0.6.0 milestone extends the project from a standalone Python package into a backend component that can be consumed through HTTP APIs.

### Concepts Learned
- FastAPI
- HTTP API design
- HTTP request and response handling
- Dependency injection
- Request validation
- API integration testing
- Separation between core business logic and framework-specific integration

---

## ✅ v0.7.0 — Redis Backend

### Objectives
- Introduce a backend abstraction for rate-limit storage.
- Preserve the existing in-memory backend.
- Add Redis-backed bucket state.
- Perform Redis-backed rate-limit processing atomically.
- Support external shared rate-limit state through Redis.
- Introduce TTL-based cleanup for Redis bucket state.

### Key Learning Objectives
- Backend abstraction
- Redis
- Shared external state
- Lua scripting
- Atomic operations
- Distributed state concepts

### Features Implemented
- Added the `RateLimiterBackend` abstraction.
- Added `InMemoryBackend` as the default in-memory implementation.
- Added `RedisBackend` for Redis-backed rate limiting.
- Moved in-memory bucket management into `InMemoryBackend`.
- Added Redis-backed bucket state using Redis hashes.
- Added Redis Lua scripting for atomic refill and request processing.
- Added Redis `TIME` for Redis-side time calculation.
- Added TTL-based cleanup for Redis bucket state.
- Added dependency injection for the Redis client.
- Added automated Redis backend tests, including concurrent request testing.

### Outcome
The project now supports multiple rate-limit storage backends through a common backend interface.
The existing in-memory implementation remains available, while the Redis backend provides externally stored bucket state and atomic Redis-side rate-limit processing.
This establishes a foundation for sharing rate-limit state across multiple application instances, although a complete distributed deployment has not yet been demonstrated.

### Concepts Learned
- Backend abstraction
- Interface-based design
- Redis data structures
- Lua scripting
- Atomic operations
- External state management
- TTL-based cleanup
- Distributed systems fundamentals

---

## ✅ v0.8.0 — Docker

### Objectives

- Containerize the application.
- Create Docker images.
- Simplify application deployment across environments.
- Run the FastAPI application together with Redis through Docker Compose.

### Key Learning Objectives

- Docker
- Containerization
- Docker Compose
- Container networking
- Deployment fundamentals

### Features Implemented

- Added `Dockerfile` for the FastAPI application.
- Added `.dockerignore` for the Docker build context.
- Added `docker-compose.yml` for the FastAPI and Redis services.
- Added Redis 7 as a containerized service.
- Added Docker Compose networking between the application and Redis.
- Added environment-based Redis configuration through `REDIS_HOST` and `REDIS_PORT`.
- Updated the FastAPI application to use the Redis-backed `RateLimiter` in the containerized deployment.

### Outcome

The project can now be deployed as a Docker Compose environment containing the FastAPI application and Redis.
The existing Redis backend remains responsible for rate-limit state and atomic request processing, while Docker provides the deployment environment and service networking.
The containerized deployment was verified through Docker image building, service startup, FastAPI-to-Redis connectivity, rate-limit enforcement, and Docker Compose lifecycle operations.

### Concepts Learned

- Docker
- Containerization
- Docker Compose
- Container networking
- Environment-based configuration
- Containerized deployment

---

## ✅ v0.9.0 — Continuous Integration

### Objectives

- Automate testing through GitHub Actions.
- Verify code quality and formatting automatically.
- Validate Docker image builds.
- Run automated checks across multiple Python versions.

### Key Learning Objectives

- GitHub Actions
- Continuous Integration
- Automated testing workflows
- CI job dependencies
- Docker build verification

### Features Implemented

- Added `.github/workflows/ci.yml`.
- Configured workflow triggers for pushes to `main` and pull requests targeting `main`.
- Added automated testing across Python 3.10, 3.11, 3.12, and 3.13.
- Added Redis 7 as a service for backend integration tests.
- Added automated linting using Ruff.
- Added formatting verification using Ruff.
- Added Docker image build verification.
- Configured the Docker Build job to run only after the Test and Lint jobs succeed.

### Outcome

The project now uses GitHub Actions to automatically validate code changes through testing, linting, formatting checks, and Docker image build verification.
The CI workflow improves development reliability by detecting issues before changes are integrated into the main branch.
This milestone implements Continuous Integration only. Automated deployment, container registry publishing, and package publishing remain future improvements.

---

## ✅ v1.0.0 — Stability & Reliability Improvements

### Objectives
- Improve time measurement reliability in the in-memory TokenBucket.
- Fix Redis bucket expiration behavior.
- Strengthen API input validation and error handling.
- Improve Docker image configuration and service startup reliability.
- Expand automated test coverage.
- Complete and verify project documentation for the stable release.

### Features Implemented
- Replaced wall-clock time with monotonic time in the in-memory TokenBucket.
- Added injectable clock support for deterministic testing.
- Replaced the fixed Redis bucket TTL with a dynamically calculated TTL based on capacity and refill rate.
- Added validation for empty and whitespace-only user identifiers.
- Added HTTP 503 responses for Redis connection errors and timeouts.
- Added Redis health checks and service readiness dependencies in Docker Compose.
- Updated Docker image configuration and `.dockerignore`.
- Maintained automated CI checks across Python 3.10–3.13, Ruff, and Docker image builds.

### Verification
- Verified all 33 automated tests.
- Verified deterministic token refill and concurrent access.
- Verified Redis integration, TTL behavior, and concurrent requests.
- Verified API validation and Redis failure handling.
- Verified Docker Compose deployment and Redis-backed rate limiting.
- Verified Ruff linting and formatting.

### Outcome
The **v1.0.0** release improves the reliability, testing, and deployment configuration of the Python Rate Limiter. It establishes a stable project milestone with documented implementation decisions, automated verification, and a maintained CI pipeline.

---

# Learning Journey

This project is intentionally built through versioned milestones.
Each release introduces one major software engineering concept instead of implementing everything at once. The objective is not only to build a rate limiter but also to understand the engineering decisions behind it.
The roadmap may evolve as the project grows, but every release focuses on one major engineering milestone. This incremental approach encourages learning the reasoning behind each feature instead of simply adding functionality.
The long-term objective is not just to build a rate limiter, but to understand how production software evolves through architecture, testing, packaging, APIs, infrastructure, and deployment.

---