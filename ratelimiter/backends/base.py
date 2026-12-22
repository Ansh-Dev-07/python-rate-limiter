from abc import ABC, abstractmethod

from ..result import RateLimitResult


class RateLimiterBackend(ABC):
    @abstractmethod
    def allow_request(self, user) -> RateLimitResult:
        pass
