# Changelog

All notable changes to this project are documented in this file.
The project follows [Semantic Versioning](https://semver.org/) to manage releases.

---

## [v1.1.0] - 2026-12-23

### Added

- Added the `RateLimitResult` dataclass to provide structured rate-limit results containing the request's allowed status, remaining tokens, and retry timing.
- Added `RateLimit-Policy` and `RateLimit` response headers to the FastAPI endpoint.
- Added the `Retry-After` response header for HTTP `429 Too Many Requests` responses.
- Added explicit Pydantic response models for successful, rate-limited, and service-unavailable API responses.
- Added API response documentation for HTTP `200`, `429`, and `503` responses.

### Changed

- Updated `RateLimiter.allow_request()` to return a `RateLimitResult` instead of a Boolean.
- Updated the backend interface and its implementations to use the shared `RateLimitResult` return type.
- Updated the FastAPI endpoint to use structured rate-limit results when constructing responses.
- Improved retry timing by rounding the calculated retry delay up to the next whole second, preventing clients from retrying too early.
- Updated API tests and Redis backend tests to verify the structured result contract and the updated response behavior.

### Verification

- Verified all 33 automated tests successfully across the core rate limiter, API, and Redis backend.
- Verified successful API responses include the expected rate-limit headers.
- Verified HTTP `429` responses include structured rate-limit information and the `Retry-After` header.
- Verified retry timing is rounded up correctly.
- Verified API response models and documented response contracts.
- Verified Docker Compose deployment and Redis-backed rate limiting.
- Verified Ruff linting and formatting.

---

## [v1.0.0] - 2026-12-13

### Changed

- Replaced wall-clock time with monotonic time in the in-memory TokenBucket implementation.
- Added injectable clock support for deterministic TokenBucket testing.
- Updated Redis bucket expiration to use a TTL based on the configured capacity and refill rate.
- Improved Docker Compose startup by adding Redis health checks and service readiness dependencies.
- Updated Docker image configuration with package updates, explicit port configuration, and pip upgrade.

### Fixed

- Fixed premature Redis bucket expiration caused by the previous fixed 60-second TTL.
- Added API validation to reject empty and whitespace-only user identifiers.
- Added HTTP 503 responses for Redis connection failures and timeouts.

### Verification

- Added and verified 33 automated tests covering the core rate limiter, API, and Redis backend.
- Verified TokenBucket concurrency and deterministic refill behavior.
- Verified Redis integration, bucket expiration, and concurrent requests.
- Verified API validation and Redis failure handling.
- Verified Docker Compose deployment and Redis-backed rate limiting.
- Verified Ruff linting and formatting.

---

## [v0.9.0] - 2026-12-08

### Added

- Added a GitHub Actions workflow at `.github/workflows/ci.yml`.
- Added automated test execution on pushes to `main` and pull requests targeting `main`.
- Added a Python version matrix covering Python 3.10, 3.11, 3.12, and 3.13.
- Added a Redis 7 service for automated Redis backend integration testing.
- Added automated linting using Ruff.
- Added automated code-format verification using Ruff.
- Added Docker image build verification through GitHub Actions.

### Changed

- Made the Docker build job depend on the successful completion of both the test and lint jobs.
- Extended the development workflow to automatically validate tests, code quality, formatting, and Docker image builds.

### Documentation

- Added `CI_CD.md` documenting the GitHub Actions workflow and its scope.
- Updated `README.md` to document the Continuous Integration workflow.
- Updated `ARCHITECTURE.md` with the CI workflow architecture.
- Updated `TESTING.md` with automated CI testing details.
- Updated `REDIS_BACKEND.md` with Redis integration testing in CI.
- Updated `DOCKER.md` with Docker build verification in CI.
- Updated `DESIGN_DECISIONS.md` with the Continuous Integration design decision.
- Updated the project timeline and version history.

### Verification

- Verified all 23 automated tests successfully.
- Verified the test suite across Python 3.10, 3.11, 3.12, and 3.13 through the CI workflow.
- Verified Ruff lint checks.
- Verified Ruff formatting checks.
- Verified Docker image build through GitHub Actions.

### Known Limitations

- No automated application deployment.
- No automated Docker image publishing to a container registry.
- No automated package publishing to PyPI.
- No demonstrated production deployment pipeline.

---

## [v0.8.0] - 2026-09-25

### Added

- Added Docker support for containerized deployment.
- Added a `Dockerfile` for building the FastAPI application image.
- Added `.dockerignore` to exclude unnecessary files from the Docker build context.
- Added `docker-compose.yml` for running the FastAPI application and Redis as separate services.
- Added Redis service configuration using Redis 7.
- Added Docker Compose networking between the FastAPI application and Redis.
- Added environment-based Redis host and port configuration through `REDIS_HOST` and `REDIS_PORT`.
- Added containerized FastAPI deployment using the existing `RedisBackend`.

### Changed

- Updated `api/main.py` to configure the Redis-backed `RateLimiter` for the containerized deployment.
- Extended the deployment architecture from a local FastAPI application to a Docker Compose environment containing FastAPI and Redis.
- Preserved the existing Redis backend implementation while adding Docker as the deployment layer.

### Documentation

- Added `DOCKER.md` with Docker build, Compose, configuration, and verification instructions.
- Updated `README.md` for v0.8.0 and Docker-based deployment.
- Updated `ARCHITECTURE.md` with the v0.8.0 containerized deployment architecture.
- Updated `DESIGN_DECISIONS.md` with the Docker deployment decision.
- Updated `TESTING.md` with Docker deployment verification.
- Updated `REDIS_BACKEND.md` to reflect the v0.8.0 deployment context.
- Updated the project roadmap and version history.

### Verification

- Verified Docker image build.
- Verified FastAPI startup inside the container.
- Verified Redis startup through Docker Compose.
- Verified FastAPI-to-Redis connectivity.
- Verified Redis-backed rate limiting through the containerized API.
- Verified successful requests followed by HTTP `429` rejection after the available tokens were exhausted.
- Verified Docker Compose `up` and `down` operations.

### Known Limitations

- Redis persistence is not configured through a persistent Docker volume.
- No Redis health checks.
- No automatic Redis reconnection or failure recovery.
- No Redis authentication or TLS configuration.
- No demonstrated multi-server production deployment.
- No CI/CD pipeline.
- No container image publishing workflow.
- Package not yet published to PyPI.

---

## [v0.7.0] - 2026-09-14

### Added
- Added the `RateLimiterBackend` abstraction for pluggable rate-limit backends.
- Added `InMemoryBackend` for the existing in-memory bucket implementation.
- Added `RedisBackend` for Redis-backed rate limiting.
- Added Redis-backed bucket state using Redis hashes.
- Added Redis Lua scripting for atomic rate-limit processing.
- Added Redis `TIME` for Redis-side time calculation.
- Added TTL-based cleanup for Redis bucket state.
- Added Redis backend integration tests.
- Added concurrent request testing for the Redis backend.

### Changed
- Refactored `RateLimiter` to delegate request processing to a configured backend.
- Moved in-memory bucket management from `RateLimiter` into `InMemoryBackend`.
- Preserved the existing in-memory implementation as the default backend when no backend is explicitly provided.
- Extended the project from a single storage implementation to a backend-based architecture.
- Added Redis as an alternative storage backend without changing the public `RateLimiter` interface.

### Documentation
- Added `REDIS_BACKEND.md`.
- Updated `ARCHITECTURE.md` to document the backend abstraction and Redis request flow.
- Updated `DESIGN_DECISIONS.md` with backend and Redis design decisions.
- Updated `TESTING.md` with Redis backend testing.
- Updated `TOKEN_BUCKET.md` to reflect the current v0.7.0 implementation.
- Updated the project roadmap and version history.

### Known Limitations
- The in-memory backend maintains state only within a single Python process.
- No complete multi-server or distributed deployment has been demonstrated.
- No Redis health checks.
- No automatic Redis reconnection or failure recovery.
- No Redis authentication/TLS configuration management.
- No dedicated Redis configuration management.
- No Docker support.
- No CI/CD pipeline.
- Package not yet published to PyPI.

---

## [v0.6.0] - 2026-08-24

### Added
- Added FastAPI integration as an HTTP layer around the existing rate-limiting package.
- Added `api/` directory for the HTTP integration.
- Added `api/main.py` containing the FastAPI application.
- Added a root `GET /` endpoint for API availability.
- Added a `POST /allow` endpoint for processing rate-limit requests.
- Added dependency injection for the `RateLimiter` instance.
- Added HTTP-level rate-limit responses using status code `429`.
- Added request validation through FastAPI/Pydantic, including validation for missing or invalid `user` values.
- Added `tests/test_api.py` for FastAPI integration testing.
- Added API tests covering successful requests, rate-limit rejection, validation errors, and independent users.

### Changed
- Extended the project from a reusable Python package into a package with an HTTP integration layer.
- Kept the core `RateLimiter` and `TokenBucket` implementation independent from FastAPI.
- Updated project documentation to reflect the v0.6.0 architecture and API integration.
- Updated testing documentation to include FastAPI integration testing.

### Documentation
- Updated `README.md` for v0.6.0.
- Updated `ARCHITECTURE.md` to document the FastAPI integration and request flow.
- Updated `TOKEN_BUCKET.md` to reflect the current v0.6.0 implementation.
- Updated `DESIGN_DECISIONS.md` with the reasoning behind the FastAPI integration.
- Updated `TESTING.md` with API test coverage and execution instructions.
- Updated the project roadmap and version history.

### Known Limitations
- In-memory storage only.
- No automatic cleanup of inactive buckets.
- No Redis backend.
- No Docker support.
- No CI/CD pipeline.
- No distributed deployment.
- Package not yet published to PyPI.

---

## [v0.5.0] - 2026-08-06

### Added
- Reorganized the project into a reusable Python package.
- Introduced the `ratelimiter/` package containing the core implementation.
- Added `pyproject.toml` for modern Python packaging.
- Added support for local installation using `pip install .` and `pip install -e .`.
- Added a dedicated `docs/` directory for project documentation.
- Added `ARCHITECTURE.md`.
- Added `TOKEN_BUCKET.md`.
- Added `DESIGN_DECISIONS.md`.
- Added `TESTING.md`.

### Changed
- Refactored the project from a single-file implementation into a modular package structure.
- Improved separation between implementation, tests, and documentation.
- Updated imports to support package-based usage.
- Improved repository organization following standard Python packaging practices.

### Documentation
- Updated `README.md` for the new package structure.
- Updated installation instructions.
- Added documentation index through the `docs/` directory.
- Updated project roadmap.
- Updated version history.
- Expanded project documentation with architecture, algorithm, design decisions, and testing guides.

### Known Limitations
- In-memory storage only.
- No automatic cleanup of inactive buckets.
- No FastAPI integration.
- No Redis backend.
- Package not yet published to PyPI.
- No Docker support.
- No CI/CD pipeline.
- No distributed deployment.

---

## [v0.4.0] - 2026-08-05

### Added
- Added automated unit tests using Python's built-in `unittest` framework.
- Added a dedicated test suite for the `RateLimiter` class.
- Added a dedicated test suite for the `TokenBucket` class.
- Added validation tests for invalid constructor parameters.
- Added functional tests for request allowance and rejection.
- Added multi-user behavior verification.
- Added token refill verification tests.

### Changed
- Replaced manual testing with automated unit tests.
- Improved project reliability and maintainability.
- Established a testing foundation for future development.
- Updated project documentation to reflect the new testing strategy.

### Documentation
- Updated `README.md` for v0.4.0.
- Updated project roadmap.
- Updated version history.
- Added instructions for running the automated test suite.

### Known Limitations
- In-memory storage only.
- No automatic cleanup of inactive buckets.
- No package structure yet.
- No FastAPI integration.
- No Redis backend.
- No Docker support.
- No CI/CD pipeline.
- No distributed deployment.

---

## [v0.3.0] - 2026-08-02

### Added
- Added thread-safe bucket creation using `threading.Lock`.
- Added thread-safe token consumption.
- Added thread-safe token refill operations.
- Added independent locking for each `TokenBucket`.
- Added synchronization for shared bucket management inside the `RateLimiter`.

### Changed
- Improved concurrency support while preserving the existing public API.
- Protected shared resources from race conditions.
- Refined the internal architecture for safe multi-threaded execution.

### Documentation
- Updated the README to reflect thread-safe functionality.
- Updated the project roadmap and version history.

### Known Limitations
- In-memory storage only.
- No automatic cleanup of inactive buckets.
- No Redis or external storage.
- No REST API integration.
- No Docker support.
- No automated unit tests.
- No CI/CD pipeline.
- No distributed deployment.

---

## [v0.2.0] - 2026-07-28

### Added
- Introduced the `RateLimiter` class as the primary interface for processing requests.
- Added support for independent token buckets for multiple users.
- Implemented lazy bucket creation using the `_get_or_create_bucket()` method.
- Added in-memory bucket management using a Python dictionary.
- Improved object-oriented architecture by separating request routing from token bucket logic.

### Changed
- Requests are now handled through the `RateLimiter` instead of interacting directly with the `TokenBucket`.
- Enhanced code organization and separation of responsibilities.

### Documentation
- Added a comprehensive `README.md`.
- Added the MIT `LICENSE`.
- Improved project documentation for GitHub.

### Known Limitations
- Not thread-safe.
- In-memory storage only.
- No automatic cleanup of inactive buckets.
- No Redis or distributed storage.
- No REST API integration.
- No automated unit tests.

---

## [v0.1.0] - 2026-07-27

### Added
- Initial implementation of the Token Bucket rate limiting algorithm.
- Configurable bucket capacity.
- Configurable token refill rate.
- Automatic lazy token refill based on elapsed time.
- Request allow/reject mechanism.
- Input validation for invalid capacity and refill rate.
- Manual testing examples.

### Known Limitations
- Supported only a single token bucket.
- No multi-user support.
- No thread safety.
- No persistence.
- No distributed architecture.

---
