from dataclasses import dataclass


@dataclass(frozen=True)
class RateLimitResult:
    limit: int
    remaining: int
    retry_after: int
    exceeded: bool
