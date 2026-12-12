"""Function decorators (Python's @ syntax). These are not yet the GoF Decorator pattern."""

from __future__ import annotations

import functools
import time
from typing import Callable, TypeVar

T = TypeVar("T")


def timed(func: Callable[..., T]) -> Callable[..., T]:
    """Measure how long each call takes; keep the last duration (seconds) in ``wrapper.last_duration``.

    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            wrapper.last_duration = time.perf_counter() - start

    wrapper.last_duration = None
    return wrapper


def retry(times: int = 3, exceptions: tuple[type[BaseException], ...] = (Exception,), delay: float = 0.0):
    """Call the function up to ``times`` times while it raises one of ``exceptions``.

    The last exception is re-raised. Exceptions not in ``exceptions`` are not retried.
    ``times < 1`` is a ValueError.
    """
    if times < 1:
        raise ValueError("times must be >= 1")

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    if attempt == times - 1:
                        raise
                    time.sleep(delay)

        return wrapper

    return decorator
