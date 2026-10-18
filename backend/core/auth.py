import hmac

from django.conf import settings
from django.core import signing
from rest_framework.permissions import BasePermission
from rest_framework.throttling import AnonRateThrottle

TOKEN_SALT = 'habitatiq-access'


def issue_token() -> str:
    return signing.dumps({'ok': True}, salt=TOKEN_SALT)


def is_valid_token(token: str) -> bool:
    try:
        signing.loads(token, salt=TOKEN_SALT, max_age=settings.ACCESS_TOKEN_MAX_AGE)
        return True
    except signing.BadSignature:
        return False


def code_matches(candidate: str) -> bool:
    return hmac.compare_digest(str(candidate).encode(), settings.ACCESS_CODE.encode())


def request_has_valid_token(request) -> bool:
    header = request.META.get('HTTP_AUTHORIZATION', '')
    scheme, _, token = header.partition(' ')
    return scheme.lower() == 'bearer' and is_valid_token(token.strip())


class HasAccessToken(BasePermission):
    """Requires a valid bearer token when ACCESS_CODE is configured; open otherwise."""

    def has_permission(self, request, view):
        return not settings.ACCESS_CODE or request_has_valid_token(request)


class AccessCodeThrottle(AnonRateThrottle):
    scope = 'access_code'
