import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)


class ErrorHandler:
    def __init__(self):
        self.error_types = {
            "ValueError": "validation_error",
            "KeyError": "client_error",
            "Exception": "server_error"
        }

    def handle_exception(
        self,
        exception: Exception,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Determine the error category, transform data,
        and log the structured error.
        """

        exception_name = type(exception).__name__

        error_type = self.error_types.get(
            exception_name,
            "server_error"
        )

        transformed_error = self.transform_error_data(
            error_type,
            exception,
            context
        )

        self.log_error(transformed_error)

        return transformed_error

    def transform_error_data(
        self,
        error_type: str,
        exception: Exception,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Convert exception and context into a
        monitoring-service-friendly payload.
        """

        return {
            "error_type": error_type,
            "exception_class": type(exception).__name__,
            "message": str(exception),
            "timestamp":
                context.get("timestamp")
                or datetime.utcnow().isoformat(),

            "user": {
                "id": context.get("user_id", "anonymous")
            },

            "request": {
                "path": context.get("request_path", "unknown")
            },

            "metadata": {
                "handled": True
            }
        }

    def log_error(
        self,
        transformed_error: Dict[str, Any]
    ) -> None:
        """
        Log structured JSON suitable for log aggregation.
        """

        logger.error(
            json.dumps(
                transformed_error,
                default=str
            )
        )


def process_user_request(
    user_id: Optional[str],
    request_path: str,
    action: str
):
    handler = ErrorHandler()

    context = {
        "user_id": user_id,
        "request_path": request_path,
        "timestamp": datetime.utcnow().isoformat()
    }

    try:

        if not action:
            raise ValueError(
                "Action cannot be empty"
            )

        if action == "get_profile":

            if not user_id:
                raise KeyError(
                    "User ID is required"
                )

            return {
                "status": "success",
                "user_id": user_id
            }

        elif action == "crash":
            raise Exception(
                "Unexpected server error"
            )

        return {
            "status": "success",
            "action": action
        }

    except Exception as e:
        error_result = handler.handle_exception(
            e,
            context
        )
        return error_result