"""Wipe all existing family data and load the real Đỗ family tree.

Source: user-confirmed structure (95 people total) — see data/family_tree.yaml
at the workspace root for the matching human-readable copy.

Usage:
    python manage.py load_real_family_tree
    python manage.py load_real_family_tree --keep-other-families
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from family_tree.models import (
    Family,
    FamilySide,
    Gender,
    Person,
    Relationship,
    RelationshipType,
)

FAMILY_SLUG = "gia-pha-do"
FAMILY_NAME = "Gia phả họ Đỗ"

# Root ancestor (drawn as a couple on paper; modelled here as one Person —
# add a separate Person for the wife later if her name becomes known).
ROOT = {
    "name": "Đỗ Văn Ry",
    "display": "Ông bà cố tổ Đỗ Văn Ry",
    "gender": Gender.MALE,
}

# Generation 2 — children of Đỗ Văn Ry (siblings).
GEN2 = [
    {"name": "Thơ Tĩnh", "display": "Bà Thơ Tĩnh", "gender": Gender.FEMALE},
    {"name": "Chánh Lượng", "display": "Ông Chánh Lượng", "gender": Gender.MALE},
    {"name": "Kỳ", "display": "Bà cố Kỳ", "gender": Gender.FEMALE},
    {"name": "Công", "display": "Bà phó Công", "gender": Gender.FEMALE},
    {"name": "Đỗ Đại Lượng", "display": "Linh mục Anton Đỗ Đại Lượng", "gender": Gender.MALE},
    {"name": "Gương", "display": "Bà giáo Gương", "gender": Gender.FEMALE},
]

# Generation 3 — keyed by Gen 2 parent name.
GEN3_BY_PARENT: dict[str, list[dict]] = {
    "Thơ Tĩnh": [
        {"name": "Do", "display": "Bà Do", "gender": Gender.FEMALE},
    ],
    "Chánh Lượng": [
        {"name": "Hằng", "display": "Bà Hằng", "gender": Gender.FEMALE},
        {"name": "Hiên", "display": "Bà Hiên", "gender": Gender.FEMALE},
        {"name": "Lạc", "display": "Bà Lạc", "gender": Gender.FEMALE},
        {"name": "Diệm", "display": "Bà Diệm", "gender": Gender.FEMALE},
    ],
    "Kỳ": [
        {"name": "Lâm", "display": "Ông Lâm", "gender": Gender.MALE},
        {"name": "Đản", "display": "Ông Đản", "gender": Gender.MALE},
        {"name": "Đán", "display": "Cha Đán", "gender": Gender.MALE},
        {"name": "Toàn", "display": "Bà Toàn", "gender": Gender.FEMALE},
        {"name": "Mai", "display": "Bà Mai", "gender": Gender.FEMALE},
    ],
    "Công": [
        {"name": "Tuyển", "display": "Ông Tuyển", "gender": Gender.MALE},
        {"name": "Ký", "display": "Ông Ký", "gender": Gender.MALE},
        {"name": "Nhật", "display": "Ông Nhật", "gender": Gender.MALE},
        {"name": "Tri", "display": "Ông Tri", "gender": Gender.MALE},
        {"name": "Mừng", "display": "Sơ Mừng", "gender": Gender.FEMALE},
    ],
}

# Generation 4 — keyed by Gen 3 parent name. Each entry: (prefix, name, gender).
# Prefix is the relationship label used in display ("Anh", "Chị", "Cha", "Sơ").
GEN4_BY_PARENT: dict[str, list[tuple[str, str, str]]] = {
    "Do": [
        ("Bà", "Đại", Gender.FEMALE),
        ("Sơ", "Thảo", Gender.FEMALE),
    ],
    "Hằng": [
        ("Anh", "Hào", Gender.MALE),
        ("Anh", "Phú", Gender.MALE),
        ("Chị", "Xuân", Gender.FEMALE),
        ("Chị", "Thu", Gender.FEMALE),
        ("Anh", "Thọ", Gender.MALE),
        ("Anh", "Khang", Gender.MALE),
        ("Chị", "Tuyết", Gender.FEMALE),
    ],
    "Lạc": [
        ("Anh", "Duy", Gender.MALE),
        ("Chị", "Hường", Gender.FEMALE),
        ("Anh", "Hùng", Gender.MALE),
        ("Chị", "Nguyệt", Gender.FEMALE),
        ("Chị", "Nhung", Gender.FEMALE),
    ],
    "Diệm": [
        ("Anh", "Hải", Gender.MALE),
        ("Anh", "Hà", Gender.MALE),
        ("Chị", "Chi", Gender.FEMALE),
        ("Chị", "Chung", Gender.FEMALE),
        ("Anh", "Thái", Gender.MALE),
        ("Chị", "Quế", Gender.FEMALE),
        ("Anh", "Hòa", Gender.MALE),
        ("Anh", "Huân", Gender.MALE),
        ("Chị", "Bình", Gender.FEMALE),
        ("Chị", "Hạnh", Gender.FEMALE),
    ],
    "Lâm": [
        ("Chị", "Hường", Gender.FEMALE),
        ("Chị", "Hương", Gender.FEMALE),
        ("Chị", "Hoa", Gender.FEMALE),
        ("Chị", "Mai", Gender.FEMALE),
        ("Chị", "Ánh", Gender.FEMALE),
        ("Anh", "Chung", Gender.MALE),
        ("Chị", "Tươi", Gender.FEMALE),
        ("Cha", "Mạnh", Gender.MALE),
        ("Chị", "Bích", Gender.FEMALE),
        ("Anh", "Cường", Gender.MALE),
        ("Chị", "Tốt", Gender.FEMALE),
    ],
    "Đản": [
        ("Chị", "Huyền", Gender.FEMALE),
        ("Anh", "Thiện", Gender.MALE),
        ("Chị", "Thuận", Gender.FEMALE),
        ("Anh", "Tân", Gender.MALE),
        ("Anh", "Kim", Gender.MALE),
        ("Anh", "Minh", Gender.MALE),
        ("Anh", "Anh", Gender.MALE),
        ("Anh", "Công", Gender.MALE),
    ],
    "Toàn": [
        ("Anh", "Năng", Gender.MALE),
        ("Anh", "Lực", Gender.MALE),
        ("Anh", "Hùng", Gender.MALE),
        ("Chị", "Nga", Gender.FEMALE),
        ("Chị", "Gấm", Gender.FEMALE),
        ("Anh", "Bắp", Gender.MALE),
    ],
    "Mai": [
        ("Chị", "Uyên", Gender.FEMALE),
        ("Chị", "Vy", Gender.FEMALE),
        ("Anh", "Minh", Gender.MALE),
        ("Chị", "Kiều", Gender.FEMALE),
        ("Anh", "Bình", Gender.MALE),
    ],
    "Tuyển": [
        ("Anh", "Thắng", Gender.MALE),
        ("Chị", "Liên", Gender.FEMALE),
        ("Anh", "Châu", Gender.MALE),
        ("Anh", "Sơn", Gender.MALE),
        ("Anh", "Chánh", Gender.MALE),
        ("Anh", "Tuấn", Gender.MALE),
        ("Anh", "Lợi", Gender.MALE),
    ],
    "Ký": [
        ("Anh", "Kiêm", Gender.MALE),
        ("Chị", "Ngoan", Gender.FEMALE),
        ("Anh", "Định", Gender.MALE),
        ("Anh", "Phi", Gender.MALE),
        ("Chị", "Thu", Gender.FEMALE),
    ],
    "Nhật": [
        ("Anh", "Huân", Gender.MALE),
        ("Anh", "Danh", Gender.MALE),
    ],
    "Tri": [
        ("Anh", "Hùng", Gender.MALE),
        ("Chị", "Loan", Gender.FEMALE),
        ("Chị", "Thúy", Gender.FEMALE),
        ("Anh", "Dũng", Gender.MALE),
        ("Anh", "Hiếu", Gender.MALE),
    ],
}


class Command(BaseCommand):
    help = "Wipe all family data and load the real Đỗ family tree."

    def add_arguments(self, parser):
        parser.add_argument(
            "--keep-other-families",
            action="store_true",
            help="Only remove the existing Đỗ family (by slug). Default: wipe all.",
        )

    def handle(self, *args, keep_other_families: bool = False, **options):
        with transaction.atomic():
            self._wipe(keep_other_families=keep_other_families)
            family = self._create_family()
            registry: dict[str, Person] = {}
            self._create_root(family, registry)
            self._create_gen2(family, registry)
            self._create_gen3(family, registry)
            self._create_gen4(family, registry)
            self._set_root_person(family, registry)

        self.stdout.write(
            self.style.SUCCESS(
                f"Loaded {Person.objects.filter(family=family).count()} people into "
                f"'{family.name}' "
                f"with {Relationship.objects.filter(family=family).count()} relationships."
            )
        )

    # ── internals ────────────────────────────────────────────────────────

    def _wipe(self, *, keep_other_families: bool) -> None:
        if keep_other_families:
            existing = Family.objects.filter(slug=FAMILY_SLUG).first()
            if existing is None:
                return
            existing.root_person = None
            existing.save(update_fields=["root_person"])
            Relationship.objects.filter(family=existing).delete()
            Person.objects.filter(family=existing).delete()
            existing.delete()
            self.stdout.write(f"Removed existing family '{FAMILY_SLUG}'.")
            return

        Relationship.objects.all().delete()
        for family in Family.objects.all():
            family.root_person = None
            family.save(update_fields=["root_person"])
        Person.objects.all().delete()
        Family.objects.all().delete()
        self.stdout.write("Wiped all existing families, people, and relationships.")

    def _create_family(self) -> Family:
        return Family.objects.create(
            name=FAMILY_NAME,
            slug=FAMILY_SLUG,
            description="Gia phả họ Đỗ, gốc tổ Ông bà cố tổ Đỗ Văn Ry.",
        )

    def _create_root(self, family: Family, registry: dict[str, Person]) -> None:
        registry[ROOT["name"]] = Person.objects.create(
            family=family,
            full_name=ROOT["name"],
            display_name=ROOT["display"],
            gender=ROOT["gender"],
            family_side=FamilySide.DAD,
            generation=1,
        )

    def _create_gen2(self, family: Family, registry: dict[str, Person]) -> None:
        root = registry[ROOT["name"]]
        for entry in GEN2:
            person = Person.objects.create(
                family=family,
                full_name=entry["name"],
                display_name=entry["display"],
                gender=entry["gender"],
                family_side=FamilySide.DAD,
                generation=2,
            )
            registry[entry["name"]] = person
            Relationship.objects.create(
                family=family,
                from_person=root,
                to_person=person,
                relationship_type=RelationshipType.PARENT_CHILD,
            )

    def _create_gen3(self, family: Family, registry: dict[str, Person]) -> None:
        for parent_name, children in GEN3_BY_PARENT.items():
            parent = registry[parent_name]
            for entry in children:
                child = Person.objects.create(
                    family=family,
                    full_name=entry["name"],
                    display_name=entry["display"],
                    gender=entry["gender"],
                    family_side=FamilySide.DAD,
                    generation=3,
                    notes=f"Con của {parent.display_name}",
                )
                registry[entry["name"]] = child
                Relationship.objects.create(
                    family=family,
                    from_person=parent,
                    to_person=child,
                    relationship_type=RelationshipType.PARENT_CHILD,
                )

    def _create_gen4(self, family: Family, registry: dict[str, Person]) -> None:
        for parent_name, children in GEN4_BY_PARENT.items():
            parent = registry.get(parent_name)
            if parent is None:
                self.stdout.write(
                    self.style.WARNING(
                        f"Gen 3 parent '{parent_name}' not found; "
                        f"skipping {len(children)} children."
                    )
                )
                continue
            for prefix, name, gender in children:
                # Several Gen 4 names repeat across branches (Hùng, Minh, Thu,
                # Hường, Bình, Huân). Person.full_name allows duplicates; the
                # `notes` field captures the parent attribution.
                child = Person.objects.create(
                    family=family,
                    full_name=name,
                    display_name=f"{prefix} {name}",
                    gender=gender,
                    family_side=FamilySide.DAD,
                    generation=4,
                    notes=f"Con của {parent.display_name}",
                )
                Relationship.objects.create(
                    family=family,
                    from_person=parent,
                    to_person=child,
                    relationship_type=RelationshipType.PARENT_CHILD,
                )

    def _set_root_person(self, family: Family, registry: dict[str, Person]) -> None:
        family.root_person = registry[ROOT["name"]]
        family.save(update_fields=["root_person"])
