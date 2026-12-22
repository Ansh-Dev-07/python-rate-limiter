# Token Bucket Algorithm

This document explains the **Token Bucket algorithm**, which forms the core of the Python Rate Limiter project.
Rather than focusing on the project architecture or implementation details, this document explains the algorithm itself—why it exists, how it works, and why it is widely used in networking and backend systems.
Current Algorithm Version: **v1.1.0**

---

# What is Rate Limiting?

Rate limiting is the process of controlling how many requests a client can make within a given period of time.
Instead of allowing unlimited access to a resource, a rate limiter enforces predefined limits to ensure fairness, protect system resources, and maintain service availability.
Without rate limiting, a single client could consume excessive resources, negatively affecting the experience of other users or even causing service outages.
Common examples include:
- API request limits
- Login attempt restrictions
- File upload limits
- Payment API protection
- Messaging systems
- Authentication services
Rate limiting is a fundamental technique used in modern distributed systems, cloud platforms, and web applications.

---

# Why Do We Need Rate Limiting?

Modern applications often serve thousands or even millions of users simultaneously.
Without request control, systems become vulnerable to problems such as:
- Resource exhaustion
- Denial-of-Service (DoS) attacks
- Unfair resource usage
- Increased infrastructure costs
- Reduced application availability
A well-designed rate limiter helps maintain predictable system behavior by ensuring that every client receives a fair share of available resources.
It improves both system reliability and user experience while protecting backend services from overload.

---

# What is the Token Bucket Algorithm?

The **Token Bucket** algorithm is one of the most widely used rate-limiting algorithms in networking and backend systems.
The basic idea is simple:
> A bucket holds a limited number of **tokens**. Every incoming request requires one token. If at least one token is available, the request is allowed and one token is consumed. Otherwise, the request is rejected until sufficient tokens are replenished.
Unlike algorithms that enforce a fixed number of requests within strict time windows, the Token Bucket algorithm allows short bursts of traffic while still enforcing an average request rate over time.
This balance between flexibility and protection makes it a popular choice for APIs, gateways, cloud services, and networking equipment.

---

## Core Concepts

The algorithm is built around four key concepts.

### 1. Bucket Capacity

The bucket has a maximum number of tokens it can hold.
Example:

```
Capacity = 5

┌───────────────┐
│ ● ● ● ● ● │
└───────────────┘

5 Tokens Available
```

Once the bucket reaches its maximum capacity, additional tokens are discarded.

---

### 2. Tokens

Each token represents permission to process **one request**.
For every accepted request:

```
1 Request
      │
      ▼
Consume 1 Token
```

If no tokens remain, the request is rejected.

---

### 3. Refill Rate

Tokens are continuously replenished over time.

For example:

```
Refill Rate = 1 token / second
```

means one new token becomes available every second until the bucket reaches its maximum capacity.

---

### 4. Burst Handling

One of the biggest advantages of the Token Bucket algorithm is its ability to allow temporary bursts of traffic.
Suppose the bucket capacity is five tokens.

```
Initial State

● ● ● ● ●

5 requests arrive immediately.

↓

All 5 requests succeed.

↓

Bucket becomes empty.

○ ○ ○ ○ ○
```

Future requests must wait for new tokens to be generated.
This allows occasional bursts while still enforcing a long-term average request rate.

---

## High-Level Workflow

The algorithm follows the same sequence for every request.

```
Incoming Request
        │
        ▼
Refill Tokens
        │
        ▼
Token Available?
     │        │
   Yes        No
    │          │
    ▼          ▼
Consume     Reject
 Token      Request
    │
    ▼
Allow Request
```

This simple workflow makes the Token Bucket algorithm efficient, predictable, and easy to implement.

---

# Lazy Refill Strategy

A naive implementation of the Token Bucket algorithm continuously adds tokens to the bucket at fixed time intervals.

For example:

```
Every Second
      │
      ▼
Add One Token
```

Although this approach is simple, it has an important drawback.
The application must continue running a background timer or thread even when no requests are arriving.
This wastes CPU time and system resources.

---

## What is Lazy Refill?

Instead of continuously generating tokens, this project uses a **lazy refill strategy**.
Tokens are replenished **only when a request arrives**.
The algorithm calculates how much time has passed since the previous request and adds the appropriate number of tokens at that moment.

```
Incoming Request
        │
        ▼
Calculate Elapsed Time
        │
        ▼
Generate Missing Tokens
        │
        ▼
Process Request
```

No background thread is required.

---

### Fractional Token Accumulation

The implementation tracks the token count using a numeric value rather than requiring tokens to be generated only as whole units.
For example, if the refill rate is:

```text
1 token / second
```

and 0.5 seconds have elapsed, the bucket may accumulate:

```text
0.5 tokens
```

A request is allowed only when at least one complete token is available.
This allows the refill calculation to represent elapsed time accurately without requiring a background timer.

---

## Example

Suppose:

```
Capacity = 5 Tokens
Refill Rate = 1 Token / Second
```

Initial state:

```
● ● ● ● ●
```

A user consumes all five tokens.

```
○ ○ ○ ○ ○
```

The user waits for **3 seconds** before making another request.
When the next request arrives:

```
Elapsed Time = 3 seconds

↓

New Tokens = 3

↓

Bucket

● ● ● ○ ○
```

The refill happens **only when the request is processed**.

---

## Why is Lazy Refill Better?

Compared with continuous refill, lazy refill provides several advantages.

### Lower Resource Usage

No timer thread is required.
The application performs work only when requests arrive.

---

### Simpler Architecture

There is no need to manage background schedulers or synchronization between refill threads and request threads.

---

### Better Scalability

As the number of users grows, the refill logic remains efficient because inactive users consume almost no processing time.

---

### Widely Used

Many production systems implement some variation of lazy refill because it provides excellent performance while keeping the implementation relatively simple.

---

## Implementation in this Project

The refill operation occurs immediately before every request is evaluated.
The algorithm:
1. Calculates the elapsed time since the previous refill.
2. Calculates the number of tokens generated during that elapsed time.
3. Adds the generated tokens to the current token count.
4. Caps the token count at the bucket capacity.
5. Updates the last refill timestamp.
6. Processes the incoming request.
This guarantees that the bucket state is always up to date without requiring continuous background processing.

### Refill Calculation

The implementation calculates newly available tokens using the elapsed time and configured refill rate:

```text
New Tokens = Elapsed Time × Refill Rate
```

The resulting token count is then capped at the configured bucket capacity:

```text
Current Tokens =
    min(Capacity, Current Tokens + New Tokens)
```

For example, with:

```text
Refill Rate = 2 tokens / second
Elapsed Time = 1.5 seconds
```

the refill calculation produces:

```text
New Tokens = 1.5 × 2
           = 3 tokens
```

The implementation then adds those tokens to the current bucket state without allowing the total to exceed the bucket capacity.

---

# Advantages

The Token Bucket algorithm is one of the most popular rate-limiting algorithms because it provides a good balance between performance, flexibility, and simplicity.

## Allows Burst Traffic

Unlike fixed-window algorithms, the Token Bucket algorithm allows clients to send multiple requests in a short period if tokens have been accumulated.
This makes applications feel more responsive while still enforcing a long-term average request rate.

---

## Efficient Resource Utilization

Using lazy refill eliminates the need for background schedulers or continuously running refill threads.
The algorithm performs work only when requests arrive.

---

## Predictable Request Rate

Although short bursts are allowed, the refill rate controls the long-term rate at which new requests can be sustained after the available tokens are consumed.
This provides fairness while protecting backend resources.

---

## Easy to Implement

The algorithm requires only a small amount of state:
- Bucket capacity
- Current token count
- Refill rate
- Last refill timestamp
This simplicity makes the algorithm easy to understand, maintain, and extend.

---

## Scalable Design

Each user maintains an independent token bucket state.
This naturally supports multi-user rate limiting and allows the project to use either in-memory or Redis-backed storage.

---

# Limitations

Although the Token Bucket algorithm is highly effective, it is not a perfect solution for every use case.

---

## Temporary Bursts Are Allowed

Because unused tokens accumulate over time, a client may send several requests at once after being inactive.
This behavior is intentional, but some systems require stricter request spacing.

---

## In-Memory and External Storage

The `TokenBucket` algorithm itself does not require a specific storage mechanism.
In the project's in-memory implementation, bucket state is stored in a Python `TokenBucket` object.
The Redis backend stores equivalent bucket state externally using Redis and performs the refill and request decision inside a Lua script.
The storage mechanism can therefore change without changing the fundamental Token Bucket algorithm.

---

## Single-Process and Shared-State Scope

The in-memory implementation provides thread-safe rate limiting within a single Python process.
Separate application instances using the in-memory backend maintain separate rate-limit state.
The Redis backend stores bucket state externally and performs rate-limit processing atomically in Redis, providing a foundation for sharing rate-limit state across multiple application instances.
However, the project has not yet demonstrated a complete distributed deployment.

---

## Time Dependency

Accurate elapsed-time measurement is essential for correct token refill calculations.
The in-memory `TokenBucket` implementation uses Python's `time.monotonic()` to measure elapsed time. Unlike `time.time()`, a monotonic clock is not affected by system clock adjustments, making it suitable for measuring time intervals.
The Redis backend uses Redis `TIME` inside its Lua script to calculate elapsed time for Redis-backed buckets.
Using separate clocks for the in-memory and Redis implementations ensures that each backend performs its refill calculations using an appropriate time source.

---

## Future Improvements

The current implementation intentionally focuses on the Token Bucket algorithm while allowing its surrounding infrastructure to evolve independently.
The project currently supports:
- In-memory bucket state with thread-safe request processing.
- Redis-backed bucket state with atomic Lua script execution.
- Lazy token refill with monotonic time-based calculations in the in-memory implementation.
- Deterministic TokenBucket testing through an injectable clock.
- Automated testing, linting, and Docker build verification through GitHub Actions.
Future releases may extend the surrounding system with:
- Automated deployment and image publishing.
- Performance benchmarking.
- Additional operational capabilities.
Docker deployment was introduced in **v0.8.0** and provides a containerized environment around the existing rate-limiting implementation.
Automated Continuous Integration through GitHub Actions was introduced in **v0.9.0**. It validates the project through automated testing, linting, and Docker build verification without changing the Token Bucket algorithm.
These improvements are expected to build upon the existing Token Bucket algorithm rather than replace it.

---

# Time & Space Complexity

The Token Bucket algorithm is designed to make request processing extremely efficient.
Each incoming request performs only a small number of operations regardless of how long the application has been running or how many requests have been processed previously.

---

## Time Complexity

### Request Processing

For every incoming request, the algorithm performs:
- Calculate elapsed time
- Refill tokens (if necessary)
- Check token availability
- Consume one token (if available)
Each of these operations takes constant time.

```text
Time Complexity = O(1)
```
This describes the algorithmic work required to process an individual bucket request. The calculation does not iterate through previous requests or generated tokens.
For the in-memory implementation, locating the bucket additionally uses an average O(1) dictionary lookup. For the Redis implementation, the rate-limit operation is executed atomically through a Lua script, but the overall request also includes communication with the Redis server.
The execution time does not depend on:
- Number of previous requests
- Number of elapsed seconds
- Bucket capacity
- Number of generated tokens
Every request requires approximately the same amount of work.

---

### Bucket Creation

When a new user sends their first request:
- Create a new `TokenBucket`
- Store it inside the user dictionary
Average complexity:

```
O(1)
```

because Python dictionary insertion is an average constant-time operation.

---

## Space Complexity

A single `TokenBucket` maintains only a fixed amount of state:
- Bucket capacity
- Current token count
- Refill rate
- Last refill timestamp
- Thread lock
Therefore, the space required by an individual bucket is:

```text
Space Complexity = O(1)
```

In the project's multi-user implementation, one bucket state is maintained for each user by the configured backend.
For `InMemoryBackend`, this means one `TokenBucket` object per user.
Therefore, the in-memory implementation's overall memory usage is:

```text
Space Complexity = O(n)
```

where:

```text
n = Number of Users with Stored Buckets
```

As more unique users access the application, one bucket is created for each user and remains stored until the limiter instance is discarded or bucket cleanup is introduced.
This distinction separates the complexity of the Token Bucket itself from the memory requirements of the project's multi-user implementation.

---

## Why is the Algorithm Efficient?

The Token Bucket algorithm avoids expensive operations such as:
- Iterating over previous requests
- Maintaining request history
- Background refill loops
- Periodic cleanup tasks
Instead, each request updates only the bucket state belonging to the requesting user.
For the in-memory implementation, only the corresponding `TokenBucket` is processed.
For the Redis implementation, only the corresponding user's Redis bucket state is processed by the Lua script.
This keeps the rate-limiting computation associated with an individual request independent of the total number of users or previous requests.
The exact end-to-end performance characteristics depend on the configured backend and, for Redis, also include communication with the Redis server.

---

## Performance Characteristics

For the project's in-memory implementation, the multi-user bucket lookup and creation operations use Python dictionary operations with average constant-time complexity.

The following complexity characteristics describe the project's in-memory implementation:

| Operation | Complexity |
|-----------|------------|
| Allow Request | **O(1)** |
| Refill Tokens | **O(1)** |
| Create Bucket | **O(1)** *(average)* |
| Lookup Bucket | **O(1)** *(average)* |
| Memory Usage | **O(n)** |

These performance characteristics remain the same regardless of how long the application has been running.

---

# Real-World Applications

The Token Bucket algorithm is widely used across networking, cloud computing, and backend systems because it provides predictable request control while allowing temporary bursts of traffic.
Some common applications include:

---

## API Rate Limiting

Modern REST APIs often limit the number of requests that a client can make within a given period.
Examples include:
- GitHub API
- Stripe API
- Google Cloud APIs
- AWS APIs
- OpenAI APIs
A Token Bucket helps ensure that one client cannot overwhelm the service while still allowing short bursts of legitimate traffic.

---

## Authentication Systems

Login endpoints are common targets for brute-force attacks.
A Token Bucket can restrict the number of login attempts made by a single user or IP address, helping to reduce unauthorized access attempts while still allowing normal users to authenticate successfully.

---

## Messaging Systems

Applications such as chat platforms and notification services often limit how quickly messages can be sent.
Examples include:
- Chat applications
- Email services
- SMS gateways
- Push notification systems
Rate limiting helps prevent spam and abusive behavior.

---

## Cloud Infrastructure

Cloud providers frequently use rate limiting to protect shared infrastructure.
Examples include:
- API gateways
- Load balancers
- Reverse proxies
- Service meshes
This ensures fair resource allocation among multiple tenants sharing the same infrastructure.

---

## Network Traffic Shaping

The Token Bucket algorithm originated in computer networking.
Routers and switches use it to regulate network bandwidth, smooth traffic bursts, and prevent congestion while maintaining an average transmission rate.

---

## Microservices

In a microservice architecture, services communicate through APIs.
Applying a Token Bucket at service boundaries helps:
- Prevent cascading failures.
- Protect downstream services from overload.
- Improve overall system stability.
- Maintain predictable performance under heavy traffic.

---

# Why This Project Uses the Token Bucket Algorithm

This project uses the Token Bucket algorithm because it offers an excellent balance between simplicity, efficiency, and practical usefulness.
It demonstrates several important software engineering concepts, including:
- Object-oriented design
- Token-based resource management
- Thread-safe state management
- Multi-user request management
- Resource protection
- Automated testing
- Package organization
- Pluggable backend architecture
These concepts make it an ideal project for learning backend development and system design while building a reusable software component.

---

# Summary

The **Token Bucket algorithm** is one of the most practical and widely adopted rate-limiting algorithms used in modern software systems.
By allowing controlled bursts of traffic while enforcing a configurable average request rate, it provides an excellent balance between performance, fairness, and simplicity.
Throughout this document, we explored:
- Why rate limiting is essential in modern applications.
- How the Token Bucket algorithm operates.
- The concept of lazy token refill.
- The advantages and limitations of the algorithm.
- Its computational complexity.
- Common real-world applications.
This project builds upon these concepts by implementing the Token Bucket algorithm as a reusable, thread-safe Python package.
Rather than implementing every possible feature at once, the project evolves incrementally through versioned releases. Each release introduces a single software engineering milestone while preserving the core principles of the Token Bucket algorithm.
With FastAPI providing an HTTP integration in **v0.6.0**, backend abstraction and Redis support introduced in **v0.7.0**, Docker deployment added in **v0.8.0**, automated Continuous Integration introduced in **v0.9.0**, and time-measurement and reliability improvements added in **v1.0.0**, the surrounding architecture can continue evolving while the underlying Token Bucket algorithm remains stable.
This demonstrates an important software engineering principle:
> **A well-designed core algorithm should remain stable while the surrounding architecture continues to evolve.**
The Token Bucket algorithm therefore serves not only as the foundation of this project, but also as an excellent example of how a simple algorithm can evolve into a production-focused backend component through thoughtful engineering and incremental design.

---
