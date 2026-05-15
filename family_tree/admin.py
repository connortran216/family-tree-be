from django.contrib import admin

from .models import (
    Family,
    FamilyMemberRole,
    MediaAsset,
    Person,
    Relationship,
    Story,
    TimelineEvent,
)


class PersonInline(admin.TabularInline):
    model = Person
    extra = 0
    fields = ["full_name", "display_name", "gender", "family_side", "generation", "is_placeholder"]
    show_change_link = True


@admin.register(Family)
class FamilyAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "root_person", "created_date"]
    search_fields = ["name", "slug", "description"]
    prepopulated_fields = {"slug": ("name",)}
    inlines = [PersonInline]


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = [
        "full_name",
        "display_name",
        "family",
        "gender",
        "family_side",
        "generation",
        "branch_name",
        "is_placeholder",
        "is_deleted",
    ]
    list_filter = ["family", "gender", "family_side", "generation", "is_placeholder", "is_deleted"]
    search_fields = ["full_name", "display_name", "branch_name", "biography", "notes"]
    autocomplete_fields = ["family"]
    fieldsets = [
        (
            None,
            {
                "fields": [
                    "family",
                    "full_name",
                    "display_name",
                    "gender",
                    "family_side",
                    "is_placeholder",
                ]
            },
        ),
        ("Life", {"fields": ["birth_date", "death_date", "generation", "branch_name"]}),
        ("Content", {"fields": ["biography", "avatar_url", "notes"]}),
        ("Soft delete", {"fields": ["is_deleted", "deleted_date"]}),
    ]


@admin.register(Relationship)
class RelationshipAdmin(admin.ModelAdmin):
    list_display = [
        "from_person",
        "relationship_type",
        "to_person",
        "family",
        "is_deleted",
        "created_date",
    ]
    list_filter = ["family", "relationship_type", "is_deleted"]
    search_fields = ["from_person__full_name", "to_person__full_name", "notes"]
    autocomplete_fields = ["family", "from_person", "to_person"]


@admin.register(MediaAsset)
class MediaAssetAdmin(admin.ModelAdmin):
    list_display = ["title", "media_type", "family", "person", "captured_date", "created_date"]
    list_filter = ["family", "media_type", "captured_date"]
    search_fields = ["title", "description", "person__full_name"]
    autocomplete_fields = ["family", "person"]


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ["title", "family", "person", "visibility", "updated_date"]
    list_filter = ["family", "visibility"]
    search_fields = ["title", "content", "person__full_name"]
    autocomplete_fields = ["family", "person"]


@admin.register(TimelineEvent)
class TimelineEventAdmin(admin.ModelAdmin):
    list_display = ["title", "event_type", "family", "person", "event_date"]
    list_filter = ["family", "event_type", "event_date"]
    search_fields = ["title", "description", "person__full_name"]
    autocomplete_fields = ["family", "person"]


@admin.register(FamilyMemberRole)
class FamilyMemberRoleAdmin(admin.ModelAdmin):
    list_display = ["family", "user", "role", "created_date"]
    list_filter = ["family", "role"]
    search_fields = ["family__name", "user__email", "user__username"]
    autocomplete_fields = ["family", "user"]
