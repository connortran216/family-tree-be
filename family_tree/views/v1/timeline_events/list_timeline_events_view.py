from django.db.models import Q, QuerySet
from django.http import HttpRequest

from family_tree.models import TimelineEvent
from family_tree.views.v1.timeline_events.router import timeline_events_router
from family_tree.views.v1.timeline_events.schemas import TimelineEventSchema


@timeline_events_router.get("/list/id-{family_id}/", response=list[TimelineEventSchema])
def list_timeline_events(request: HttpRequest, family_id: int) -> QuerySet[TimelineEvent]:
    return (
        TimelineEvent.objects.filter(family_id=family_id)
        .filter(Q(person__isnull=True) | Q(person__is_deleted=False))
        .order_by(
            "event_date",
            "created_date",
        )
    )
