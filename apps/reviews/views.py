from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Review
from .permissions import IsAuthorOrReadOnly
from .selectors import (
    get_location_or_404,
    get_review_or_404,
    get_reviews_for_location,
)
from .serializers import ReviewSerializer, ReviewVoteSerializer
from .services import ReviewService, ReviewVoteService


class LocationReviewViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ReviewSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated()]
        return [AllowAny()]

    def get_queryset(self):
        location_id = self.kwargs['location_id']
        return get_reviews_for_location(location_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['location'] = get_location_or_404(self.kwargs['location_id'])
        return context

    def perform_create(self, serializer):
        location = get_location_or_404(self.kwargs['location_id'])
        review = ReviewService.create_review(
            location=location,
            author=self.request.user,
            validated_data=serializer.validated_data,
        )
        serializer.instance = review


class ReviewViewSet(
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ReviewSerializer
    queryset = Review.objects.select_related('author', 'location').all()

    def get_permissions(self):
        if self.action == 'vote':
            return [IsAuthenticated()]
        if self.action in ('partial_update', 'destroy'):
            return [IsAuthenticated(), IsAuthorOrReadOnly()]
        return [AllowAny()]

    def get_object(self):
        obj = get_review_or_404(self.kwargs['pk'])
        self.check_object_permissions(self.request, obj)
        return obj

    def perform_update(self, serializer):
        review = self.get_object()
        updated_review = ReviewService.update_review(
            review=review,
            validated_data=serializer.validated_data,
        )
        serializer.instance = updated_review

    @action(detail=True, methods=['post'], url_path='vote')
    def vote(self, request, pk=None):
        review = self.get_object()
        serializer = ReviewVoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        vote = ReviewVoteService.vote(
            review=review,
            user=request.user,
            value=serializer.validated_data['value'],
        )

        return Response(
            {
                'detail': 'Vote counted.',
                'review_id': review.id,
                'value': vote.value,
                'likes_count': review.likes_count,
                'dislikes_count': review.dislikes_count,
            },
            status=status.HTTP_200_OK,
        )