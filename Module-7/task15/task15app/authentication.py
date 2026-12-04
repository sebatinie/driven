"""
Original code - problems found and fixed:

  1. `header.startswith(self.keyword)` matched "Bearer" with no space and look-alikes such as
     "Bearerx abc" / "BearerToken". The spec says the header must start with "Bearer " (with the
     trailing space), otherwise return None so other authenticators can run.
  2. An UNKNOWN token returned None, silently falling through to anonymous. The spec says an
     unknown token must raise AuthenticationFailed.
  3. `header.split(" ")` with len == 2 accepted "Bearer " (empty token -> a pointless DB query) and
     mis-handled doubled spaces. The token is now taken after the prefix and must be non-empty
     and contain no whitespace.
  4. "Invalid token" lookups no longer leak whether a key prefix exists (single exact-match query).
Kept as-is: select_related("user") (one query), inactive users rejected, authenticate_header
(so failures return 401 + WWW-Authenticate instead of 403).
"""
from rest_framework import authentication, exceptions

from .models import ApiToken


class BearerTokenAuthentication(authentication.BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        header = request.META.get("HTTP_AUTHORIZATION", "")

        prefix = f"{self.keyword} "
        if not header.startswith(prefix):
            return None  # not our scheme: let other authenticators try

        token_key = header[len(prefix):]
        if not token_key.strip() or any(ch.isspace() for ch in token_key):
            raise exceptions.AuthenticationFailed("Malformed Authorization header.")

        try:
            token = ApiToken.objects.select_related("user").get(key=token_key)
        except ApiToken.DoesNotExist:
            raise exceptions.AuthenticationFailed("Invalid token.")

        if not token.user.is_active:
            raise exceptions.AuthenticationFailed("User inactive or deleted.")

        return (token.user, token)

    def authenticate_header(self, request):
        return self.keyword
