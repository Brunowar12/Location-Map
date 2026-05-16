from django.shortcuts import get_object_or_404

from apps.locations.models import Location
from .models import Review


def get_location_or_404(location_id: int) -> Location:
    return get_object_or_404(Location, pk=location_id)


def get_review_or_404(review_id: int) -> Review:
    return get_object_or_404(
        Review.objects.select_related('author', 'location'),
        pk=review_id,
    )


def get_reviews_for_location(location_id: int):
    return (
        Review.objects.select_related('author', 'location')
        .filter(location_id=location_id)
        .order_by('-created_at')
    )