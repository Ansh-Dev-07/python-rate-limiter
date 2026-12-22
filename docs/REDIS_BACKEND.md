# Redis Backend

## Overview

Version `v0.7.0` introduces Redis as an alternative storage backend for the rate limiter.

Current Documentation Version: **v1.1.0**

The earlier versions of the project stored user buckets inside a Python dictionary:

```text
RateLimiter
    ↓
Python Dictionary
    ↓
User → TokenBucket
````

This approach works well for a single application process, but the bucket state exists only inside that process.

If the application is running on multiple servers, each server would have its own independent dictionary:

```text
                ┌── Server 1 ── Python Dictionary
                │
User Requests ──┤
                │
                └── Server 2 ── Python Dictionary
```

The same user could therefore have different rate-limit states depending on which server handled the request.

Redis provides shared external storage for the bucket state:

```text
                ┌── Server 1 ──┐
                │              │
User Requests  ─┤              ├── Redis
                │              │
                └── Server 2 ──┘
```

Instead of keeping bucket state inside the application process, the `RedisBackend` stores it in Redis.

This makes the rate limiter architecture suitable as a foundation for applications where multiple application processes or servers need to access the same rate-limit state.

---

## What Changed in v0.7.0

The main change in v0.7.0 is not a change to the Token Bucket algorithm itself.

The Token Bucket algorithm remains responsible for:

* capacity
* refill rate
* token calculation
* request allowance
* request rejection

The major change is **where and how the bucket state is stored and updated**.

Previously:

```text
RateLimiter
    ↓
InMemoryBackend
    ↓
TokenBucket
    ↓
Python memory
```

With Redis:

```text
RateLimiter
    ↓
RateLimiterBackend
    ↓
RedisBackend
    ↓
Lua Script
    ↓
Redis
```

The project can therefore use different storage implementations while keeping the public `RateLimiter` interface simple.

---

# 1. Why Redis?

## The Limitation of In-Memory Storage

The in-memory backend stores buckets in a Python dictionary:

```python
self.buckets = {}
```

Each user is associated with a `TokenBucket` instance:

```text
buckets
├── user_1 → TokenBucket
├── user_2 → TokenBucket
├── user_3 → TokenBucket
└── ...
```

This is simple and efficient, but the state belongs to the Python process.

For example:

```text
Application Server 1
└── user_1 → 3 tokens

Application Server 2
└── user_1 → 5 tokens
```

Both servers believe they have different states for the same user.

This becomes a problem when the application is scaled across multiple processes or servers.

## Shared external state with Redis

Redis moves the bucket state outside the application process:

```text
Application Server 1 ──┐
                       │
Application Server 2 ──┼── Redis
                       │
Application Server 3 ──┘
```

All application instances can access the same user bucket.

The important architectural change is therefore:

```text
Process-local state
        ↓
External shared state
```

Redis does not replace the Token Bucket algorithm. It provides a shared location in which the bucket state can be stored and updated.

---

# 2. Redis Backend Architecture

The Redis backend follows the same backend abstraction introduced in v0.7.0.

```text
                    RateLimiter
                         │
                         ▼
                RateLimiterBackend
                         │
                         ▼
                   RedisBackend
                         │
                         ▼
                    Lua Script
                         │
                         ▼
                       Redis
```

The `RateLimiter` no longer needs to know whether the state is stored in memory or Redis.

It delegates the request to the configured backend:

```python
def allow_request(self, user):
    return self.backend.allow_request(user)
```

The backend is responsible for handling the storage-specific implementation.

---

## Backend Abstraction

The common backend interface is defined by `RateLimiterBackend`:

```python
class RateLimiterBackend(ABC):

    @abstractmethod
    def allow_request(self, user):
        pass
```

Both storage implementations follow this interface:

```text
RateLimiterBackend
       │
       ├── InMemoryBackend
       │
       └── RedisBackend
```

This allows the same `RateLimiter` class to work with different storage systems.

### Structured Result Contract (v1.1.0)

In **v1.1.0**, the backend return contract was extended from a Boolean value to a structured `RateLimitResult`.

Both `InMemoryBackend` and `RedisBackend` now return the same result structure, defined in `ratelimiter/result.py`.

The result contains three attributes:

| Attribute | Description |
|---|---|
| `allowed` | Whether the request is allowed. |
| `remaining` | Number of tokens remaining after processing the request. |
| `retry_after` | Estimated time in seconds until a rejected request is expected to become eligible again. |

The `retry_after` value is `None` when the request is allowed.

This gives the caller access to the outcome and relevant rate-limit information without requiring it to know which backend processed the request.

The Redis backend continues to perform its bucket operations atomically through the Lua script. The structured result extends the Python-facing backend contract without changing the underlying Token Bucket algorithm.

---

# 3. Redis Data Model

Each user receives a separate Redis key.

The key format is:

```text
ratelimiter:user:<user>
```

For example, for a user named `Ansh`:

```text
ratelimiter:user:Ansh
```

The backend stores the bucket state as a Redis hash.

Conceptually:

```text
ratelimiter:user:Ansh
├── current_tokens
└── last_refill_time
```

### `current_tokens`

Stores the current number of tokens available in the bucket.

### `last_refill_time`

Stores the timestamp used as the reference point for calculating token refill.

The Redis hash contains the state required by the backend to calculate and update the bucket on subsequent requests.
---

# 4. Redis Token Bucket Flow

When a request arrives, `RedisBackend.allow_request()` generates the user's Redis key:

```python
key = f"{self.KEY_PREFIX}{user}"
```

The backend then executes the Lua script using Redis `EVAL`.

The operation follows this general flow:

```text
Request
   ↓
Generate user key
   ↓
Execute Lua script
   ↓
Read bucket state
   ↓
Get current Redis time
   ↓
Calculate elapsed time
   ↓
Calculate refill
   ↓
Cap tokens at capacity
   ↓
Consume one token if available
   ↓
Update bucket state
   ↓
Refresh TTL
   ↓
Return result
```

The Python application does not perform these individual operations separately.

They are performed inside Redis through the Lua script.

---

# 5. Why Lua?

A rate limiter needs to perform several related operations:

```text
Read current state
        ↓
Calculate refill
        ↓
Check availability
        ↓
Consume token
        ↓
Write new state
```

If these operations were performed independently from Python, another request could execute between them.

## Unsafe Approach

A simplified non-atomic approach could look like:

```text
Request A                Request B

GET tokens
                         GET tokens
Calculate
                         Calculate
Consume
                         Consume
SET tokens
                         SET tokens
```

Both requests could read the same old state before either request updates it.

This creates a race condition.

For a rate limiter, that could result in more requests being accepted than the configured capacity allows.

---

## Atomic Lua Execution

The Redis backend instead executes the complete operation through one Lua script:

```text
             Lua Script
                 │
        ┌────────┴────────┐
        │                 │
      Read              Calculate
        │                 │
        └────────┬────────┘
                 │
              Consume
                 │
              Update
                 │
               TTL
```

The script performs:

1. Read the existing bucket state.
2. Obtain the current Redis server time.
3. Calculate elapsed time.
4. Calculate newly available tokens.
5. Cap the result at bucket capacity.
6. Consume one token if at least one token is available.
7. Write the updated state back to Redis.
8. Refresh the bucket expiration time.

The complete bucket operation is executed inside a single Redis Lua script invocation.

This keeps the read → calculate → consume → update sequence together instead of spreading it across multiple client-side commands.

---

# 6. Redis Server Time

The Redis backend uses:

```lua
redis.call("TIME")
```

to obtain the current time.

The Lua script receives:

```text
seconds
microseconds
```

and converts them into milliseconds.

```text
Redis TIME
    ↓
seconds + microseconds
    ↓
current_time_ms
```

The resulting timestamp is used to calculate how much time has passed since the previous refill.

---

## Why Use Redis Time?

The bucket state is stored and updated in Redis.
Using Redis's own clock keeps the time calculation inside the same system that performs the state update.
The Redis backend therefore does not depend on the application server's local clock for its refill calculation.
The two backends use different time sources appropriate to their implementations:

```text
InMemoryBackend
      ↓
TokenBucket
      ↓
Python time.monotonic()

RedisBackend
      ↓
Lua Script
      ↓
Redis TIME
```

The in-memory implementation uses `time.monotonic()` to measure elapsed time reliably. It also supports an injectable clock for deterministic testing.
The Redis implementation obtains time directly from Redis using `redis.call("TIME")`.

---

# 7. Lazy Refill in Redis

The Redis backend also uses lazy token refill.

Tokens are not continuously generated in the background.

Instead, when a request arrives, the Lua script calculates how many tokens should have been added since the previous refill.

The calculation is based on:

```text
elapsed time × refill rate
```

The resulting token count is capped at the configured capacity:

```text
refilled_tokens =
    min(capacity, current_tokens + new_tokens)
```

If at least one token is available:

```text
refilled_tokens >= 1
```

one token is consumed and the request is allowed.

Otherwise, the request is rejected.

---

# 8. TTL and Automatic Cleanup

Redis introduces another useful feature: key expiration.

In v1.0.0, the backend calculates the bucket TTL dynamically from the configured capacity and refill rate:

```python
self.bucket_ttl = max(1, math.ceil(capacity / refill_rate))
```

This calculation ensures that an inactive bucket remains available long enough for its tokens to refill completely before Redis expires its state.

The TTL is rounded up to the next whole second, with a minimum value of one second.

After processing a request, the Lua script executes:

```lua
redis.call("EXPIRE", KEYS[1], bucket_ttl)
```

The expiration time is refreshed whenever the bucket is accessed. This means Redis removes inactive bucket state after the configured inactivity period.

## Active User

When a user continues making requests:

```text
Request
   ↓
Bucket exists
   ↓
Request processed
   ↓
TTL refreshed
   ↓
Bucket remains
```

## Inactive User

When the user stops making requests:

```text
Bucket exists
   ↓
No more requests
   ↓
TTL expires
   ↓
Redis removes the key
```

This provides automatic cleanup for inactive Redis-backed buckets.

The TTL is refreshed whenever the bucket is accessed, so the expiration represents inactivity rather than a fixed lifetime from bucket creation.

---

## In-Memory vs Redis Cleanup

The cleanup behavior differs between the two backends.

### In-memory

```text
Python Dictionary
      ↓
Bucket remains stored
```

There is currently no automatic expiration mechanism for inactive in-memory buckets.

### Redis

```text
Redis Hash
      ↓
     TTL
      ↓
Automatic expiration
```

Redis therefore provides automatic cleanup of inactive bucket state.

---

# 9. RedisBackend Configuration

`RedisBackend` receives three values:

```python
RedisBackend(
    capacity,
    refill_rate,
    client
)
```

The Redis client is injected into the backend rather than being created internally.

Conceptually:

```text
Application
    │
    ├── creates Redis client
    │
    └── passes client
             ↓
       RedisBackend
             ↓
          Redis
```

This keeps connection creation outside the backend itself and makes the backend easier to control and test.

The current implementation does not provide a dedicated Redis configuration or connection-management layer.

---

# 10. Current Scope

The Redis backend currently provides:

* Redis-backed bucket storage
* Per-user rate-limit state
* Token Bucket refill logic
* Atomic request processing through Lua
* Redis server-side time
* Dynamically calculated bucket TTL
* Automatic expiration of inactive Redis buckets
* Shared external bucket state
* Backend abstraction through `RateLimiterBackend`
* Structured `RateLimitResult` returned by the backend
* Injected Redis client
* Automated Redis integration tests

The current implementation does not yet provide:

* Automatic Redis reconnection
* Application-level Redis failure recovery
* Authentication configuration
* TLS configuration
* Redis persistence configuration
* Automatic switching between Redis and in-memory backends
* A demonstrated multi-server deployment

Docker Compose provides a Redis health check and waits for Redis to become healthy before starting the API service.
At the API layer, Redis connection failures and timeouts are translated into HTTP 503 responses. This provides basic failure handling, but does not implement automatic reconnection or recovery.
The `v0.7.0` Redis backend introduced shared external bucket storage, while `v0.8.0` added Docker-based deployment of the FastAPI application and Redis service.
Starting with `v0.9.0`, the project also includes a GitHub Actions CI workflow that runs Redis backend integration tests using a Redis 7 service. The workflow executes the complete test suite across Python 3.10, 3.11, 3.12, and 3.13.

---

# 11. Testing

Redis-specific behavior is tested in:

```text
tests/test_redis_backend.py
```

The Redis backend test suite covers bucket creation, capacity exhaustion, token refill, independent users, invalid configuration, concurrent requests, bucket expiration, and TTL calculation.

### New User Request

Verifies that a new user's first request is allowed and that the expected token state is stored in Redis.

### Capacity Exhaustion

Verifies that requests are rejected after the configured bucket capacity is exhausted.

### Token Refill

Verifies that tokens become available again after sufficient time has elapsed.

### Independent Users

Verifies that different users receive independent Redis-backed buckets.

### Invalid Capacity

Verifies that invalid capacity values raise `ValueError`.

### Invalid Refill Rate

Verifies that invalid refill rates raise `ValueError`.

### Concurrent Requests

Uses multiple threads to verify that concurrent requests are processed safely and that capacity is respected.

### Bucket Expiration

Verifies that an inactive Redis bucket expires after its configured TTL.

### Bucket TTL Calculation

Verifies that the bucket TTL is calculated from the configured capacity and refill rate, ensuring sufficient time for complete token refill before expiration.

---

## Redis Test Environment

The Redis tests require:

1. The Python `redis` package.
2. A running Redis server.
3. Redis accessible at:

```text
localhost:6379
```

The Redis test suite is therefore different from the purely in-memory unit tests because it depends on an external Redis service.

---

## Redis Testing in CI

The Redis backend integration tests are also executed automatically through GitHub Actions.
The CI workflow:
- Starts a Redis 7 service with a health check.
- Runs the Redis integration tests as part of the complete `unittest` suite.
- Executes tests across Python 3.10, 3.11, 3.12, and 3.13.
This ensures that Redis-backed functionality is verified automatically across the supported Python version matrix whenever changes are pushed to `main` or a pull request targets `main`.

---

# 12. Architecture Summary

The evolution of the project can now be represented as:

```text
v0.1
Single Token Bucket
        ↓
v0.2
Multi-user Dictionary
        ↓
v0.3
Thread-safe In-memory Backend
        ↓
v0.4
Automated Testing
        ↓
v0.5
Python Package
        ↓
v0.6
FastAPI Integration
        ↓
v0.7
Backend Abstraction
        ↓
 ┌──────┴───────┐
 ↓              ↓
In-Memory      Redis
Backend        Backend
                  ↓
                 Lua
                  ↓
             Atomic State
                  ↓
                 TTL
```

The important architectural transition in v0.7.0 is:

```text
Application-owned state
        ↓
Backend abstraction
        ↓
Externally shared state
```

This creates the foundation for further infrastructure and deployment improvements in later versions.

In `v1.0.0`, the Redis backend also receives a reliability improvement: bucket expiration is calculated dynamically from capacity and refill rate instead of relying on a fixed 60-second TTL.

The `v0.8.0` deployment layer builds on this Redis architecture:

```text
v0.8

FastAPI Container
        ↓
   RateLimiter
        ↓
   RedisBackend
        ↓
 Redis Container
```

Docker Compose provides the deployment environment and service networking, while the Redis backend continues to handle the rate-limit state and atomic request processing.

The `v0.9.0` development milestone adds automated Continuous Integration through GitHub Actions:

```text
v0.9

GitHub Actions
      |
      ├── Test
      |     └── Python 3.10–3.13 + Redis 7
      |
      ├── Lint
      |     └── Ruff
      |
      └── Docker Build
            └── Depends on Test and Lint
```

This CI workflow validates the project independently of its runtime architecture. It does not perform automated deployment or Docker image publishing.

The `v1.0.0` release improves the reliability of the existing Redis implementation through dynamically calculated bucket expiration, API-level handling of Redis connection failures, and improved automated verification.

The `v1.1.0` milestone extends the backend result contract:

```text
v1.1

RateLimiter
     |
     v
Configured Backend
     |
     v
RateLimitResult
     |
     ├── allowed
     ├── remaining
     └── retry_after
```

Both available backends return the same structured result, allowing the FastAPI integration to construct more informative HTTP responses without moving rate-limit calculations into the API layer.
The v1.1.0 change affects the Python-facing result contract rather than the Redis storage model or the Token Bucket algorithm.

---

# 13. Future Evolution

Potential future work includes:
* Dedicated Redis connection management
* Application-level health monitoring
* Automatic Redis reconnection
* Advanced failure recovery mechanisms
* Redis authentication and TLS configuration
* Redis persistence configuration
* Configurable Redis failure policies
* Multi-instance application deployment
* Automated deployment and image publishing
* Production deployment
* Additional backend implementations
The Docker-based deployment introduced in v0.8.0 provides the current containerized environment for the FastAPI application and Redis backend, while the areas above remain outside the current implementation.

---
