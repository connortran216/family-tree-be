from collections import defaultdict, deque
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.utils import timezone
from ninja.errors import HttpError

from family_tree.models import Family, Person, Relationship, RelationshipType


def get_family_people(family: Family) -> QuerySet[Person]:
    return family.people.filter(is_deleted=False).order_by("full_name")


def get_family_relationships(family: Family) -> QuerySet[Relationship]:
    return (
        family.relationships.select_related("from_person", "to_person")
        .filter(
            is_deleted=False,
            from_person__is_deleted=False,
            to_person__is_deleted=False,
        )
        .all()
    )


def calculate_generation_map(family: Family) -> dict[UUID, int]:
    """Calculate generation numbers from the family's selected root person.

    Generation is intentionally derived from direct parent-child relationships.
    `Person.generation` can still be used as a manual fallback or cached display value,
    but it should not be the source of truth.
    """
    root_person = family.root_person
    if root_person is None:
        return {}

    child_ids_by_parent_id: dict[UUID, list[UUID]] = defaultdict(list)
    parent_child_relationships = (
        family.relationships.filter(
            relationship_type=RelationshipType.PARENT_CHILD,
            is_deleted=False,
            from_person__is_deleted=False,
            to_person__is_deleted=False,
        ).values_list("from_person_id", "to_person_id")
    )

    for parent_id, child_id in parent_child_relationships:
        child_ids_by_parent_id[parent_id].append(child_id)

    generation_by_person_id: dict[UUID, int] = {root_person.id: 1}
    queue: deque[UUID] = deque([root_person.id])

    while queue:
        parent_id = queue.popleft()
        parent_generation = generation_by_person_id[parent_id]

        for child_id in child_ids_by_parent_id[parent_id]:
            next_generation = parent_generation + 1
            existing_generation = generation_by_person_id.get(child_id)
            if existing_generation is not None and existing_generation <= next_generation:
                continue

            generation_by_person_id[child_id] = next_generation
            queue.append(child_id)

    return generation_by_person_id


def build_tree_payload(family: Family) -> dict:
    generation_by_person_id = calculate_generation_map(family)
    people = list(get_family_people(family))
    relationships = list(get_family_relationships(family))

    return {
        "family": family,
        "people": people,
        "relationships": relationships,
        "generation_by_person_id": generation_by_person_id,
    }


def get_person_or_404(person_id: UUID) -> Person:
    try:
        return Person.objects.select_related("family").get(id=person_id, is_deleted=False)
    except Person.DoesNotExist as exc:
        raise HttpError(404, "Person not found.") from exc


def get_family_or_404(family_id: UUID) -> Family:
    try:
        return Family.objects.select_related("root_person").get(id=family_id)
    except Family.DoesNotExist as exc:
        raise HttpError(404, "Family not found.") from exc


def get_relationship_or_404(relationship_id: UUID) -> Relationship:
    try:
        return Relationship.objects.select_related("family", "from_person", "to_person").get(
            id=relationship_id,
            is_deleted=False,
            from_person__is_deleted=False,
            to_person__is_deleted=False,
        )
    except Relationship.DoesNotExist as exc:
        raise HttpError(404, "Relationship not found.") from exc


def create_relationship(
    *,
    family_id: UUID,
    from_person_id: UUID,
    to_person_id: UUID,
    relationship_type: str,
    start_date=None,
    end_date=None,
    notes: str = "",
) -> Relationship:
    if from_person_id == to_person_id:
        raise HttpError(400, "A relationship cannot point to the same person.")

    from_person = get_person_or_404(from_person_id)
    to_person = get_person_or_404(to_person_id)
    if from_person.family_id != family_id or to_person.family_id != family_id:
        raise HttpError(400, "Both people must belong to the selected family.")

    relationship = Relationship(
        family_id=family_id,
        from_person=from_person,
        to_person=to_person,
        relationship_type=relationship_type,
        start_date=start_date,
        end_date=end_date,
        notes=notes,
    )
    try:
        relationship.full_clean()
        relationship.save()
    except ValidationError as exc:
        detail = exc.message_dict if hasattr(exc, "message_dict") else str(exc)
        raise HttpError(400, detail) from exc
    except IntegrityError as exc:
        raise HttpError(409, "Relationship already exists.") from exc

    return relationship


def create_person(*, family_id: UUID, person_data: dict, connection_data: dict | None) -> Person:
    get_family_or_404(family_id)
    connection_data = connection_data or {}
    related_person_id = connection_data.get("related_person_id")
    relationship_to_related_person = connection_data.get("relationship_to_related_person")
    if bool(related_person_id) != bool(relationship_to_related_person):
        raise HttpError(
            400,
            "Both related_person_id and relationship_to_related_person are required together.",
        )

    with transaction.atomic():
        person = Person(family_id=family_id, **person_data)
        try:
            person.full_clean()
            person.save()
        except ValidationError as exc:
            raise HttpError(
                400,
                exc.message_dict if hasattr(exc, "message_dict") else str(exc),
            ) from exc

        if related_person_id and relationship_to_related_person:
            create_person_connection(
                family_id=family_id,
                person=person,
                related_person_id=related_person_id,
                relationship_to_related_person=relationship_to_related_person,
            )

    return person


def create_person_connection(
    *,
    family_id: UUID,
    person: Person,
    related_person_id: UUID,
    relationship_to_related_person: str,
) -> Relationship:
    related_person = get_person_or_404(related_person_id)
    if related_person.family_id != family_id:
        raise HttpError(400, "Related person must belong to the selected family.")

    if relationship_to_related_person == "child_of":
        return create_relationship(
            family_id=family_id,
            from_person_id=related_person.id,
            to_person_id=person.id,
            relationship_type=RelationshipType.PARENT_CHILD,
        )

    if relationship_to_related_person == "parent_of":
        return create_relationship(
            family_id=family_id,
            from_person_id=person.id,
            to_person_id=related_person.id,
            relationship_type=RelationshipType.PARENT_CHILD,
        )

    if relationship_to_related_person == "spouse_of":
        return create_relationship(
            family_id=family_id,
            from_person_id=person.id,
            to_person_id=related_person.id,
            relationship_type=RelationshipType.SPOUSE,
        )

    raise HttpError(400, "Unsupported relationship to related person.")


def update_person(*, person: Person, person_data: dict) -> Person:
    for field_name, value in person_data.items():
        setattr(person, field_name, value)

    try:
        person.full_clean()
        person.save()
    except ValidationError as exc:
        raise HttpError(
            400,
            exc.message_dict if hasattr(exc, "message_dict") else str(exc),
        ) from exc

    return person


def soft_delete_person(person: Person) -> None:
    deleted_date = timezone.now()
    with transaction.atomic():
        person.is_deleted = True
        person.deleted_date = deleted_date
        person.save(update_fields=["is_deleted", "deleted_date", "updated_date"])
        person.family.relationships.filter(
            is_deleted=False,
        ).filter(
            from_person=person,
        ).update(is_deleted=True, deleted_date=deleted_date, updated_date=deleted_date)
        person.family.relationships.filter(
            is_deleted=False,
        ).filter(
            to_person=person,
        ).update(is_deleted=True, deleted_date=deleted_date, updated_date=deleted_date)
