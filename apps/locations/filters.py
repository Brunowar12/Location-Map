import django_filters
from .models import Location, Category


class LocationFilter(django_filters.FilterSet):
    # Category filter
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.all(),
        field_name='category',
        label='Category'
    )
    category_slug = django_filters.CharFilter(
        field_name='category__slug',
        lookup_expr='exact',
        label='Slug categories'
    )

    # Rating filter
    rating_min = django_filters.NumberFilter(
        field_name='average_rating',
        lookup_expr='gte',
        label='Rating from'
    )
    rating_max = django_filters.NumberFilter(
        field_name='average_rating',
        lookup_expr='lte',
        label='Rating to'
    )

    class Meta:
        model = Location
        fields = ('category', 'category_slug', 'rating_min', 'rating_max')