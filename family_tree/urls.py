from ninja import Router

from family_tree.utils.django_ninja_util import import_view_modules
from family_tree.views.v1.authentication.router import auth_router
from family_tree.views.v1.families.router import family_router
from family_tree.views.v1.media_assets.router import media_assets_router
from family_tree.views.v1.people.router import people_router
from family_tree.views.v1.relationships.router import relationships_router
from family_tree.views.v1.stories.router import stories_router
from family_tree.views.v1.timeline_events.router import timeline_events_router

import_view_modules("family_tree.views")

urlpatterns = []

v1_router = Router(tags=["v1"])
v1_router.add_router("/auth/session", auth_router)
v1_router.add_router("/family-tree/families", family_router)
v1_router.add_router("/family-tree/people", people_router)
v1_router.add_router("/family-tree/relationships", relationships_router)
v1_router.add_router("/family-tree/media-assets", media_assets_router)
v1_router.add_router("/family-tree/stories", stories_router)
v1_router.add_router("/family-tree/timeline-events", timeline_events_router)
