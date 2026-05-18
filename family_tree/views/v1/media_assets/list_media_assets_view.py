from django.db.models import Q, QuerySet
from django.http import HttpRequest

from family_tree.models import MediaAsset
from family_tree.views.v1.media_assets.router import media_assets_router
from family_tree.views.v1.media_assets.schemas import MediaAssetSchema


@media_assets_router.get("/list/id-{family_id}/", response=list[MediaAssetSchema])
def list_media_assets(request: HttpRequest, family_id: int) -> QuerySet[MediaAsset]:
    return (
        MediaAsset.objects.filter(family_id=family_id)
        .filter(Q(person__isnull=True) | Q(person__is_deleted=False))
        .order_by(
            "-captured_date",
            "-created_date",
        )
    )
