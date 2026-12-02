import logging
from django.http import HttpResponse

logger = logging.getLogger(__name__)

ALLOWED_METHODS = {'GET', 'POST', 'PUT', 'DELETE'}
MAX_CONTENT_LENGTH = 10485760


class SecurityValidationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        print("Middleware Executed")
        response = self.get_response(request)
        return response