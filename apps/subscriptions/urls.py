from django.urls import path

from .views import LocationSubscriptionView

urlpatterns = [
    path(
        'locations/<int:location_id>/subscription/',
        LocationSubscriptionView.as_view(),
        name='location-subscription',
    ),
    path(
        'locations/<int:location_id>/subscribe/',
        LocationSubscriptionView.as_view(),
        name='location-subscribe',
    ),
]