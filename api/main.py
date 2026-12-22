import math
import os
from typing import Literal

import redis
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

from ratelimiter import RateLimiter
from ratelimiter.backends.redis_backend import RedisBackend


class AllowRequest(BaseModel):
    user: str

    @field_validator("user")
    @classmethod
    def validate_user(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("User identifier cannot be empty")
        return value


class AllowResponse(BaseModel):
    user: str
    allowed: Literal[True]
    remaining: float


class RateLimitExceededResponse(BaseModel):
    user: str
    allowed: Literal[False]
    remaining: float
    retry_after: int


class ServiceUnavailableResponse(BaseModel):
    detail: str


redis_host = os.getenv("REDIS_HOST", "localhost")
redis_port = int(os.getenv("REDIS_PORT", "6379"))

RATE_LIMIT_CAPACITY = 5

redis_client = redis.Redis(
    host=redis_host,
    port=redis_port,
    socket_connect_timeout=2,
    socket_timeout=2,
)

app = FastAPI()
redis_backend = RedisBackend(
    capacity=RATE_LIMIT_CAPACITY, refill_rate=1, client=redis_client
)

limiter = RateLimiter(backend=redis_backend)


def get_limiter():
    return limiter


@app.get("/")
def root():
    return {"message": "Rate Limiter API is running"}


@app.post(
    "/allow",
    response_model=AllowResponse,
    responses={
        200: {
            "headers": {
                "RateLimit-Policy": {
                    "description": "Rate limit policy applied to the user.",
                    "schema": {"type": "string"},
                },
                "RateLimit": {
                    "description": "Current available request allowance.",
                    "schema": {"type": "string"},
                },
            }
        },
        429: {
            "model": RateLimitExceededResponse,
            "headers": {
                "RateLimit-Policy": {
                    "description": "Rate limit policy applied to the user.",
                    "schema": {"type": "string"},
                },
                "RateLimit": {
                    "description": "Current available request allowance.",
                    "schema": {"type": "string"},
                },
                "Retry-After": {
                    "description": "Seconds to wait before retrying.",
                    "schema": {"type": "integer"},
                },
            },
        },
        503: {"model": ServiceUnavailableResponse},
    },
)
def allow(
    request: AllowRequest,
    response: Response,
    limiter: RateLimiter = Depends(get_limiter),
):
    try:
        result = limiter.allow_request(request.user)
    except (
        redis.exceptions.ConnectionError,
        redis.exceptions.TimeoutError,
    ) as exc:
        raise HTTPException(
            status_code=503,
            detail="Rate limiting service temporarily unavailable",
        ) from exc

    rate_limit_headers = {
        "RateLimit-Policy": f"default;q={RATE_LIMIT_CAPACITY}",
        "RateLimit": f"default;a={math.floor(result.remaining)}",
    }

    if result.allowed:
        response.headers.update(rate_limit_headers)
        return {
            "user": request.user,
            "allowed": result.allowed,
            "remaining": result.remaining,
        }
    retry_after = math.ceil(result.retry_after)
    return JSONResponse(
        status_code=429,
        content={
            "user": request.user,
            "allowed": False,
            "remaining": result.remaining,
            "retry_after": retry_after,
        },
        headers={
            **rate_limit_headers,
            "Retry-After": str(retry_after),
        },
    )
