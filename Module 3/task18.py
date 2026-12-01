import logging
import asyncio
import time
from enum import Enum
from typing import Callable, Any
from functools import wraps


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


class ErrorCategory(Enum):
    VALIDATION_ERROR = "validation"
    DATABASE_ERROR = "database"
    API_ERROR = "api"
    UNKNOWN_ERROR = "unknown"


# Sample custom exceptions
class DatabaseError(Exception):
    pass


class ExternalAPIError(Exception):
    pass


class AsyncLogger:
    def __init__(self, log_queue_size: int = 100):
        self.queue = asyncio.Queue(maxsize=log_queue_size)
        self.logger = logging.getLogger(__name__)

    async def log_async(
        self,
        level: str,
        message: str,
        error_category: ErrorCategory
    ):
        log_record = {
            "timestamp": time.time(),
            "level": level,
            "category": error_category.value,
            "message": message
        }

        try:
            self.queue.put_nowait(log_record)
        except asyncio.QueueFull:
            # Prevent blocking; drop oldest log
            await self.queue.get()
            self.queue.put_nowait(log_record)

    async def _process_logs(self):
        while True:
            log_record = await self.queue.get()

            getattr(
                self.logger,
                log_record["level"].lower(),
                self.logger.error
            )(
                f"[{log_record['category']}] "
                f"{log_record['message']}"
            )

            self.queue.task_done()


def categorize_exception(exc: Exception) -> ErrorCategory:

    if isinstance(exc, ValueError):
        return ErrorCategory.VALIDATION_ERROR

    if isinstance(exc, DatabaseError):
        return ErrorCategory.DATABASE_ERROR

    if isinstance(exc, ExternalAPIError):
        return ErrorCategory.API_ERROR

    return ErrorCategory.UNKNOWN_ERROR


def retry_with_backoff(
    max_retries: int = 3,
    initial_delay: float = 1.0
):
    def decorator(func: Callable) -> Callable:

        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:

            delay = initial_delay

            for attempt in range(max_retries):

                try:
                    return await func(*args, **kwargs)

                except (DatabaseError, ExternalAPIError):

                    if attempt == max_retries - 1:
                        raise

                    await asyncio.sleep(delay)
                    delay *= 2      # Exponential backoff

        return wrapper

    return decorator


@retry_with_backoff(max_retries=3)
async def call_external_service():

    # Simulate transient API failure
    raise ExternalAPIError("API timeout")


async def main():

    logger = AsyncLogger()

    # Start background logging worker
    asyncio.create_task(logger._process_logs())

    try:
        await call_external_service()

    except Exception as exc:

        category = categorize_exception(exc)

        await logger.log_async(
            level="ERROR",
            message=str(exc),
            error_category=category
        )

    # Allow logger to flush
    await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())