import os

import redis
from fastapi import Depends, FastAPI, HTTPException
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


redis_host = os.getenv("REDIS_HOST", "localhost")
redis_port = int(os.getenv("REDIS_PORT", "6379"))

redis_client = redis.Redis(
    host=redis_host,
    port=redis_port,
    socket_connect_timeout=2,
    socket_timeout=2,
)

app = FastAPI()
redis_backend = RedisBackend(capacity=5, refill_rate=1, client=redis_client)

limiter = RateLimiter(backend=redis_backend)


def get_limiter():
    return limiter


@app.get("/")
def root():
    return {"message": "Rate Limiter API is running"}


@app.post("/allow")
def allow(request: AllowRequest, limiter: RateLimiter = Depends(get_limiter)):
    try:
        allowed = limiter.allow_request(request.user)
    except (
        redis.exceptions.ConnectionError,
        redis.exceptions.TimeoutError,
    ) as exc:
        raise HTTPException(
            status_code=503,
            detail="Rate limiting service temporarily unavailable",
        ) from exc

    if allowed:
        return {"user": request.user, "allowed": allowed}
    else:
        raise HTTPException(status_code=429, detail="Too Many Requests!")
