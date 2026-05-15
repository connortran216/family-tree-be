from django.test import TestCase
from ninja.errors import HttpError

from family_tree.models import Family, Person, Relationship, RelationshipType
from family_tree.services import (
    calculate_generation_map,
    create_person,
    create_relationship,
    get_family_people,
    get_family_relationships,
    soft_delete_person,
)


class FamilyTreeServiceTests(TestCase):
    def setUp(self):
        self.family = Family.objects.create(name="Nguyen Family", slug="nguyen-family")
        self.root = Person.objects.create(family=self.family, full_name="Nguyen Van To")
        self.child = Person.objects.create(family=self.family, full_name="Nguyen Van A")
        self.grandchild = Person.objects.create(family=self.family, full_name="Nguyen Van A1")
        self.family.root_person = self.root
        self.family.save(update_fields=["root_person"])
        Relationship.objects.create(
            family=self.family,
            from_person=self.root,
            to_person=self.child,
            relationship_type=RelationshipType.PARENT_CHILD,
        )
        Relationship.objects.create(
            family=self.family,
            from_person=self.child,
            to_person=self.grandchild,
            relationship_type=RelationshipType.PARENT_CHILD,
        )

    def test_calculate_generation_map_from_root_person(self):
        generation_by_person_id = calculate_generation_map(self.family)

        self.assertEqual(generation_by_person_id[self.root.id], 1)
        self.assertEqual(generation_by_person_id[self.child.id], 2)
        self.assertEqual(generation_by_person_id[self.grandchild.id], 3)

    def test_create_person_as_child_of_existing_person(self):
        person = create_person(
            family_id=self.family.id,
            person_data={"full_name": "Nguyen Van A2"},
            connection_data={
                "related_person_id": self.child.id,
                "relationship_to_related_person": "child_of",
            },
        )

        self.assertTrue(
            Relationship.objects.filter(
                family=self.family,
                from_person=self.child,
                to_person=person,
                relationship_type=RelationshipType.PARENT_CHILD,
                is_deleted=False,
            ).exists()
        )

    def test_create_person_as_parent_of_existing_person(self):
        person = create_person(
            family_id=self.family.id,
            person_data={"full_name": "Nguyen Van To Lai"},
            connection_data={
                "related_person_id": self.root.id,
                "relationship_to_related_person": "parent_of",
            },
        )

        self.assertTrue(
            Relationship.objects.filter(
                family=self.family,
                from_person=person,
                to_person=self.root,
                relationship_type=RelationshipType.PARENT_CHILD,
                is_deleted=False,
            ).exists()
        )

    def test_create_spouse_connection(self):
        person = create_person(
            family_id=self.family.id,
            person_data={"full_name": "Tran Thi B"},
            connection_data={
                "related_person_id": self.child.id,
                "relationship_to_related_person": "spouse_of",
            },
        )

        self.assertTrue(
            Relationship.objects.filter(
                family=self.family,
                from_person=person,
                to_person=self.child,
                relationship_type=RelationshipType.SPOUSE,
                is_deleted=False,
            ).exists()
        )

    def test_create_person_rejects_partial_connection_data(self):
        with self.assertRaises(HttpError):
            create_person(
                family_id=self.family.id,
                person_data={"full_name": "Nguyen Van A3"},
                connection_data={"related_person_id": self.child.id},
            )

    def test_create_relationship_rejects_cross_family_people(self):
        other_family = Family.objects.create(name="Other", slug="other")
        other_person = Person.objects.create(family=other_family, full_name="Other Person")

        with self.assertRaises(HttpError):
            create_relationship(
                family_id=self.family.id,
                from_person_id=self.root.id,
                to_person_id=other_person.id,
                relationship_type=RelationshipType.PARENT_CHILD,
            )

    def test_create_relationship_rejects_self_reference(self):
        with self.assertRaises(HttpError):
            create_relationship(
                family_id=self.family.id,
                from_person_id=self.root.id,
                to_person_id=self.root.id,
                relationship_type=RelationshipType.PARENT_CHILD,
            )

    def test_soft_deleted_people_and_relationships_are_hidden(self):
        soft_delete_person(self.child)

        self.assertNotIn(self.child, list(get_family_people(self.family)))
        self.assertFalse(get_family_relationships(self.family).exists())
        self.assertNotIn(self.child.id, calculate_generation_map(self.family))
