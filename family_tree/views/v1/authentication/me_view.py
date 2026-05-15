from django.http import HttpRequest

from family_tree.auth import get_request_user
from family_tree.auth_services import build_session_user
from family_tree.views.v1.authentication.router import auth_router
from family_tree.views.v1.authentication.schemas import SessionStatusSchema


@auth_router.get("/me/", response=SessionStatusSchema)
def get_current_session(request: HttpRequest) -> SessionStatusSchema:
    user = get_request_user(request)
    if not user.is_authenticated:
        return SessionStatusSchema(authenticated=False)

    return SessionStatusSchema(authenticated=True, user=build_session_user(user))
