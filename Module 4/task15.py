import time
from datetime import datetime

# In-memory cache for request logs
request_log = {}


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Capture request details
        timestamp = datetime.now().isoformat()

        # Process the request
        response = self.get_response(request)

        # Log request and response details
        request_log[timestamp] = {
            "path": request.path,
            "method": request.method,
            "status_code": response.status_code
        }

        return response


def get_request_log():
    """
    Returns all log entries sorted by timestamp
    in descending order (newest first).
    """
    return dict(
        sorted(
            request_log.items(),
            key=lambda item: item[0],
            reverse=True
        )
    )