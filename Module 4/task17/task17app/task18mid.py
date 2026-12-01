import logging

from django.http import HttpResponse

logger = logging.getLogger(__name__)

ALLOWED_METHODS = {'GET', 'POST', 'PUT', 'DELETE'}
MAX_CONTENT_LENGTH = 10485760  # 10 MB


class SecurityValidationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        print("Middleware Executed")
        # 1. Validate HTTP method
        if request.method not in ALLOWED_METHODS:
            reason = f"Method '{request.method}' not allowed"
            self._log_rejection(request, reason)

            return HttpResponse(
                "Method Not Allowed",
                status=405
            )

        # 2. Validate Content-Length for POST and PUT requests
        if request.method in {'POST', 'PUT'}:
            content_length = request.META.get('CONTENT_LENGTH')

            # Missing Content-Length header
            if not content_length:
                reason = "Missing Content-Length header"
                self._log_rejection(request, reason)

                return HttpResponse(
                    "Payload Too Large",
                    status=413
                )

            try:
                content_length = int(content_length)

                # Negative values are invalid
                if content_length < 0:
                    raise ValueError

            except (ValueError, TypeError):
                reason = "Invalid Content-Length header"
                self._log_rejection(request, reason)

                return HttpResponse(
                    "Payload Too Large",
                    status=413
                )

            # Size exceeds maximum allowed
            if content_length > MAX_CONTENT_LENGTH:
                reason = (
                    f"Content-Length exceeds limit "
                    f"({content_length} bytes)"
                )
                self._log_rejection(request, reason)

                return HttpResponse(
                    "Payload Too Large",
                    status=413
                )

        # Allow request to continue
        response = self.get_response(request)
        return response

    def _log_rejection(self, request, reason):
        logger.warning(
            "Rejected request | Method=%s | Path=%s | Reason=%s",
            request.method,
            request.path,
            reason
        )