from uuid import UUID

from ninja import Schema


class CsrfTokenSchema(Schema):
    csrf_token: str


class SessionLoginInput(Schema):
    username_or_email: str
    password: str


class SessionFamilyRoleSchema(Schema):
    family_id: UUID
    family_name: str
    role: str


class SessionUserSchema(Schema):
    id: int
    username: str
    email: str
    full_name: str
    is_staff: bool
    is_superuser: bool
    roles: list[SessionFamilyRoleSchema]


class SessionStatusSchema(Schema):
    authenticated: bool
    user: SessionUserSchema | None = None


class SessionLogoutResponse(Schema):
    authenticated: bool
    detail: str
