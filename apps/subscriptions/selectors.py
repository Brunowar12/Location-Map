from django.shortcuts import get_object_or_404

from apps.locations.models import Location
from .models import Subscription


def get_location_or_404(location_id: int) -> Location:
    return get_object_or_404(Location, pk=location_id)


def get_subscription(user, location: Location):
    return Subscription.objects.filter(user=user, location=location).first()


def get_location_subscribers(location: Location):
    return (
        Subscription.objects.select_related('user', 'location')
        .filter(location=location)
    )