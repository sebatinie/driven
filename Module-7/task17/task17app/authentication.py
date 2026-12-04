"""
PrefixedTokenAuthentication - accepts "Bearer <token>" and the legacy "Token <token>".

Behaviour (as specified):
  * no Authorization header                      -> None (let other authenticators run)
  * header with an unsupported keyword           -> None
  * supported keyword but unknown token          -> AuthenticationFailed("Invalid token")
  * token belongs to an inactive user            -> AuthenticationFailed("User is inactive")
  * otherwise                                    -> (user, token)

Design decisions where the spec is silent:
  * keyword matching is case-insensitive (like DRF's own TokenAuthentication);
  * "Bearer" / "Token" followed by NO token, or by extra parts ("Token a b"), cannot be a known
    token, so it raises AuthenticationFailed("Invalid token").
"""
from rest_framework import authentication, exceptions

from .models import ApiToken


class PrefixedTokenAuthentication(authentication.BaseAuthentication):
    keywords = ("Bearer", "Token")

    def authenticate(self, request):
        header = request.META.get("HTTP_AUTHORIZATION", "")
        if not header:
            return None

        parts = header.split()  # splits on any whitespace, ignores extra spaces
        if not parts:
            return None

        keyword = parts[0]
        if keyword.lower() not in {k.lower() for k in self.keywords}:
            return None  # unsupported scheme (Basic, Digest, ...)

        if len(parts) != 2:
            raise exceptions.AuthenticationFailed("Invalid token")
        token_key = parts[1]

        try:
            token = ApiToken.objects.select_related("user").get(key=token_key)
        except ApiToken.DoesNotExist:
            raise exceptions.AuthenticationFailed("Invalid token")

        if not token.user.is_active:
            raise exceptions.AuthenticationFailed("User is inactive")

        return (token.user, token)

    def authenticate_header(self, request):
        # Makes DRF answer failures with 401 + WWW-Authenticate instead of 403.
        return self.keywords[0]
