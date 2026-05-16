from django.urls import path

from .views import LocationReviewViewSet, ReviewViewSet

location_review_list = LocationReviewViewSet.as_view({
    'get': 'list',
    'post': 'create',
})

review_detail = ReviewViewSet.as_view({
    'get': 'retrieve',
    'patch': 'partial_update',
    'delete': 'destroy',
})

review_vote = ReviewViewSet.as_view({
    'post': 'vote',
})

urlpatterns = [
    path(
        'locations/<int:location_id>/reviews/',
        location_review_list,
        name='location-reviews',
    ),
    path(
        'reviews/<int:pk>/',
        review_detail,
        name='review-detail',
    ),
    path(
        'reviews/<int:pk>/vote/',
        review_vote,
        name='review-vote',
    ),
]