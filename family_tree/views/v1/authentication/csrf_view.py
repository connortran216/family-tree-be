from django.http import HttpRequest
from django.middleware.csrf import get_token

from family_tree.views.v1.authentication.router import auth_router
from family_tree.views.v1.authentication.schemas import CsrfTokenSchema


@auth_router.get("/csrf/", response=CsrfTokenSchema)
def get_csrf_token(request: HttpRequest) -> CsrfTokenSchema:
    return CsrfTokenSchema(csrf_token=get_token(request))
