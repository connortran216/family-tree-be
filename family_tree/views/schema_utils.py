from ninja import Schema


def schema_dump(
    schema: Schema,
    *,
    exclude: set[str] | None = None,
    exclude_unset: bool = False,
) -> dict:
    if hasattr(schema, "model_dump"):
        return schema.model_dump(exclude=exclude, exclude_unset=exclude_unset)

    return schema.dict(exclude=exclude, exclude_unset=exclude_unset)
