from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .selectors import get_location_or_404, get_subscription
from .serializers import SubscriptionSerializer
from .services import SubscriptionService


class LocationSubscriptionView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request, location_id):
        location = get_location_or_404(location_id)
        subscription = get_subscription(request.user, location)

        return Response(
            {
                'is_subscribed': subscription is not None,
                'location_id': location.id,
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request, location_id):
        location = get_location_or_404(location_id)
        subscription, created = SubscriptionService.subscribe(
            user=request.user,
            location=location,
        )

        return Response(
            {
                'detail': 'Subscription created.' if created else 'You are already subscribed.',
                'subscription': SubscriptionSerializer(subscription).data,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request, location_id):
        location = get_location_or_404(location_id)
        deleted = SubscriptionService.unsubscribe(
            user=request.user,
            location=location,
        )

        if not deleted:
            return Response(
                {'detail': 'Subscription not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(status=status.HTTP_204_NO_CONTENT)