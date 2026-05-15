from dataclasses import dataclass
from uuid import UUID

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.models import AbstractBaseUser
from django.http import HttpRequest
from ninja.errors import HttpError

from family_tree.auth import require_csrf_for_unsafe_request
from family_tree.models import FamilyMemberRole


@dataclass(frozen=True)
class SessionFamilyRole:
    family_id: UUID
    family_name: str
    role: str


@dataclass(frozen=True)
class SessionUser:
    id: int
    username: str
    email: str
    full_name: str
    is_staff: bool
    is_superuser: bool
    roles: list[SessionFamilyRole]


def login_with_password(
    *,
    request: HttpRequest,
    username_or_email: str,
    password: str,
) -> SessionUser:
    require_csrf_for_unsafe_request(request)
    username = resolve_username(username_or_email)
    user = authenticate(request, username=username, password=password)
    if user is None:
        raise HttpError(401, "Invalid username/email or password.")

    login(request, user)
    return build_session_user(user)


def logout_session(request: HttpRequest) -> None:
    require_csrf_for_unsafe_request(request)
    logout(request)


def build_session_user(user: AbstractBaseUser) -> SessionUser:
    roles = [
        SessionFamilyRole(
            family_id=member_role.family_id,
            family_name=member_role.family.name,
            role=member_role.role,
        )
        for member_role in FamilyMemberRole.objects.select_related("family").filter(user=user)
    ]

    return SessionUser(
        id=user.id,
        username=user.get_username(),
        email=getattr(user, "email", ""),
        full_name=user.get_full_name(),
        is_staff=getattr(user, "is_staff", False),
        is_superuser=getattr(user, "is_superuser", False),
        roles=roles,
    )


def resolve_username(username_or_email: str) -> str:
    identifier = username_or_email.strip()
    if "@" not in identifier:
        return identifier

    user_model = get_user_model()
    user = user_model.objects.filter(email__iexact=identifier).first()
    if user is None:
        return identifier

    return user.get_username()
