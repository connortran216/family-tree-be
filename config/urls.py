from typing import Any

from django.conf import settings
from django.contrib import admin
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404, JsonResponse
from django.urls import path
from ninja import NinjaAPI
from ninja.errors import ValidationError as NinjaValidationError
from pydantic import ValidationError as PydanticValidationError

from family_tree.urls import v1_router

extra_config: dict[str, Any] = (
    {
        "docs_url": None,
        "openapi_url": None,
    }
    if not settings.DEBUG
    else {}
)

api = NinjaAPI(
    title="Family Tree API",
    version="0.1.0",
    description="API for the Family Tree service",
    urls_namespace="api",
    **extra_config,
)
api.add_router("v1", v1_router)


@api.exception_handler(Http404)
@api.exception_handler(ObjectDoesNotExist)
def handle_not_found(request, exc):
    return api.create_response(request, {"detail": "Not found."}, status=404)


@api.exception_handler(NinjaValidationError)
@api.exception_handler(PydanticValidationError)
def handle_validation_error(request, exc):
    return api.create_response(request, {"detail": str(exc)}, status=400)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", api.urls),
    path("health-check/", lambda _: JsonResponse({"status": "ok"})),
]
