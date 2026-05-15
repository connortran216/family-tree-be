from uuid import UUID

from ninja import ModelSchema

from family_tree.models import MediaAsset


class MediaAssetSchema(ModelSchema):
    family_id: UUID
    person_id: UUID | None = None

    class Meta:
        model = MediaAsset
        fields = [
            "id",
            "media_type",
            "title",
            "file_url",
            "description",
            "captured_date",
            "created_date",
        ]
