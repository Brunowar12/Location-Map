from .models import Subscription


class SubscriptionService:
    @staticmethod
    def subscribe(*, user, location):
        subscription, created = Subscription.objects.get_or_create(
            user=user,
            location=location,
        )
        return subscription, created

    @staticmethod
    def unsubscribe(*, user, location) -> bool:
        deleted_count, _ = Subscription.objects.filter(
            user=user,
            location=location,
        ).delete()
        return deleted_count > 0