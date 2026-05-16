from django.db.models import QuerySet
from .models import Location, Category


def get_all_locations() -> QuerySet:
    return Location.objects.select_related(
        'category', 'created_by'
    ).all()


def get_location_by_id(location_id: int) -> Location:
    return Location.objects.select_related(
        'category', 'created_by'
    ).get(pk=location_id)


def get_all_categories() -> QuerySet:
    return Category.objects.all()