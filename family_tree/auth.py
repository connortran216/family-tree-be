from uuid import UUID

from django.contrib.auth.models import AnonymousUser
from django.http import HttpRequest
from django.middleware.csrf import CsrfViewMiddleware
from ninja.errors import HttpError

from family_tree.models import FamilyMemberRole, Role

WRITE_ROLES = {Role.OWNER, Role.ADMIN}
SAFE_HTTP_METHODS = {"GET", "HEAD", "OPTIONS", "TRACE"}


def get_request_user(request: HttpRequest):
    return getattr(request, "user", AnonymousUser())


def require_authenticated(request: HttpRequest):
    require_csrf_for_unsafe_request(request)
    user = get_request_user(request)
    if not user.is_authenticated:
        raise HttpError(401, "Authentication required.")

    return user


def require_family_write_access(request: HttpRequest, family_id: UUID) -> None:
    user = require_authenticated(request)
    if user.is_superuser:
        return

    has_role = FamilyMemberRole.objects.filter(
        family_id=family_id,
        user=user,
        role__in=WRITE_ROLES,
    ).exists()
    if not has_role:
        raise HttpError(403, "You do not have permission to manage this family.")


def require_csrf_for_unsafe_request(request: HttpRequest) -> None:
    if request.method in SAFE_HTTP_METHODS:
        return

    csrf_failure_response = CsrfViewMiddleware(lambda request: None).process_view(
        request,
        None,
        (),
        {},
    )
    if csrf_failure_response is not None:
        raise HttpError(403, "CSRF verification failed.")
