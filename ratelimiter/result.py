from dataclasses import dataclass


@dataclass
class RateLimitResult:
    allowed: bool
    remaining: float
    retry_after: float | None
