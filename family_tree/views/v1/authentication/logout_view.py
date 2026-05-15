from django.http import HttpRequest

from family_tree.auth_services import logout_session
from family_tree.views.v1.authentication.router import auth_router
from family_tree.views.v1.authentication.schemas import SessionLogoutResponse


@auth_router.post("/logout/", response=SessionLogoutResponse)
def logout_current_session(request: HttpRequest) -> SessionLogoutResponse:
    logout_session(request)
    return SessionLogoutResponse(authenticated=False, detail="Logged out.")
