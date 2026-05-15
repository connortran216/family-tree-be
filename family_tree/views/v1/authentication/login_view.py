from django.http import HttpRequest

from family_tree.auth_services import login_with_password
from family_tree.views.response_schemas import ErrorResponse
from family_tree.views.v1.authentication.router import auth_router
from family_tree.views.v1.authentication.schemas import SessionLoginInput, SessionStatusSchema


@auth_router.post(
    "/login/",
    response={200: SessionStatusSchema, 401: ErrorResponse},
)
def login_session(request: HttpRequest, payload: SessionLoginInput) -> SessionStatusSchema:
    user = login_with_password(
        request=request,
        username_or_email=payload.username_or_email,
        password=payload.password,
    )
    return SessionStatusSchema(authenticated=True, user=user)
