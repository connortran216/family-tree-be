import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from family_tree.models import (
    Family,
    FamilyMemberRole,
    Person,
    Relationship,
    RelationshipType,
    Role,
)


class FamilyTreeApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.family = Family.objects.create(name="Nguyen Family", slug="nguyen-family")
        self.root = Person.objects.create(
            family=self.family,
            full_name="Nguyen Van To",
            branch_name="Chi Truong",
        )
        self.child = Person.objects.create(family=self.family, full_name="Nguyen Van A")
        self.family.root_person = self.root
        self.family.save(update_fields=["root_person"])
        self.relationship = Relationship.objects.create(
            family=self.family,
            from_person=self.root,
            to_person=self.child,
            relationship_type=RelationshipType.PARENT_CHILD,
        )
        user_model = get_user_model()
        self.admin_user = user_model.objects.create_user(username="admin", password="password")
        self.viewer_user = user_model.objects.create_user(username="viewer", password="password")
        FamilyMemberRole.objects.create(family=self.family, user=self.admin_user, role=Role.ADMIN)
        FamilyMemberRole.objects.create(family=self.family, user=self.viewer_user, role=Role.VIEWER)

    def test_public_read_apis_work_without_login(self):
        response = self.client.get(f"/api/v1/family-tree/people/list/id-{self.family.id}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_anonymous_user_cannot_call_auth_required_api(self):
        response = self.client.get(f"/api/v1/family-tree/people/manage-list/id-{self.family.id}/")

        self.assertEqual(response.status_code, 401)

    def test_viewer_cannot_create_person(self):
        self.client.login(username="viewer", password="password")

        response = self.client.post(
            "/api/v1/family-tree/people/create/",
            data=json.dumps({"family_id": str(self.family.id), "full_name": "Nguyen Van B"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_create_person_with_relationship(self):
        self.client.login(username="admin", password="password")

        response = self.client.post(
            "/api/v1/family-tree/people/create/",
            data=json.dumps(
                {
                    "family_id": str(self.family.id),
                    "full_name": "Nguyen Van A1",
                    "related_person_id": str(self.child.id),
                    "relationship_to_related_person": "child_of",
                }
            ),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        person_id = response.json()["id"]
        self.assertTrue(
            Relationship.objects.filter(
                from_person=self.child,
                to_person_id=person_id,
                relationship_type=RelationshipType.PARENT_CHILD,
                is_deleted=False,
            ).exists()
        )

    def test_admin_can_update_person(self):
        self.client.login(username="admin", password="password")

        response = self.client.patch(
            f"/api/v1/family-tree/people/update/id-{self.child.id}/",
            data=json.dumps({"display_name": "Bac A"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.child.refresh_from_db()
        self.assertEqual(self.child.display_name, "Bac A")

    def test_soft_deleted_person_disappears_from_public_list_tree_and_search(self):
        self.client.login(username="admin", password="password")

        delete_response = self.client.delete(
            f"/api/v1/family-tree/people/delete/id-{self.child.id}/"
        )
        list_response = self.client.get(f"/api/v1/family-tree/people/list/id-{self.family.id}/")
        tree_response = self.client.get(f"/api/v1/family-tree/families/tree/id-{self.family.id}/")
        search_response = self.client.get(
            f"/api/v1/family-tree/people/search/id-{self.family.id}/",
            {"q": "Nguyen Van A"},
        )

        self.assertEqual(delete_response.status_code, 200)
        self.assertEqual([person["id"] for person in list_response.json()], [str(self.root.id)])
        self.assertEqual(
            [person["id"] for person in tree_response.json()["people"]],
            [str(self.root.id)],
        )
        self.assertEqual(search_response.json(), [])

    def test_admin_can_create_and_delete_relationship(self):
        self.client.login(username="admin", password="password")
        new_person = Person.objects.create(family=self.family, full_name="Tran Thi B")

        create_response = self.client.post(
            "/api/v1/family-tree/relationships/create/",
            data=json.dumps(
                {
                    "family_id": str(self.family.id),
                    "from_person_id": str(new_person.id),
                    "to_person_id": str(self.root.id),
                    "relationship_type": RelationshipType.SPOUSE,
                }
            ),
            content_type="application/json",
        )
        relationship_id = create_response.json()["id"]
        delete_response = self.client.delete(
            f"/api/v1/family-tree/relationships/delete/id-{relationship_id}/"
        )

        self.assertEqual(create_response.status_code, 201)
        self.assertEqual(delete_response.status_code, 200)
        self.assertTrue(Relationship.objects.get(id=relationship_id).is_deleted)
