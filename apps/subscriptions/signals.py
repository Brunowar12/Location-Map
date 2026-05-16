from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.subscriptions.tasks import send_new_review_notifications
from .models import Review
from .services import ReviewService


@receiver(post_save, sender=Review)
def update_location_rating_after_review_save(sender, instance, created, **kwargs):
    ReviewService.recalculate_location_metrics(instance.location)
    ReviewService.invalidate_location_cache(instance.location_id)

    if created:
        send_new_review_notifications.delay(instance.id)


@receiver(post_delete, sender=Review)
def update_location_rating_after_review_delete(sender, instance, **kwargs):
    ReviewService.recalculate_location_metrics(instance.location)
    ReviewService.invalidate_location_cache(instance.location_id)