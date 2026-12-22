import time
from threading import Lock

from .result import RateLimitResult


class TokenBucket:
    def __init__(self, capacity, refill_rate, clock=time.monotonic):
        if capacity <= 0:
            raise ValueError("Capacity must be greater than 0")
        self.capacity = capacity
        if refill_rate <= 0:
            raise ValueError("Refill rate must be greater than 0")
        self.refill_rate = refill_rate
        self.current_tokens = capacity
        self.clock = clock
        current_time = self.clock()
        self.last_refill_time = current_time
        self.lock = Lock()

    def allow_request(self):
        with self.lock:
            self._refill_tokens()
            if self.current_tokens >= 1:
                self.current_tokens -= 1
                return RateLimitResult(
                    allowed=True, remaining=self.current_tokens, retry_after=None
                )
            else:
                retry_after = (1 - self.current_tokens) / self.refill_rate
                return RateLimitResult(
                    allowed=False,
                    remaining=self.current_tokens,
                    retry_after=retry_after,
                )

    def _refill_tokens(self):
        current_time = self.clock()
        elapsed_time = current_time - self.last_refill_time
        new_token_amt = elapsed_time * self.refill_rate
        self.current_tokens = min(self.capacity, self.current_tokens + new_token_amt)
        self.last_refill_time = current_time
