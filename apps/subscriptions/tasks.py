from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from apps.reviews.models import Review
from .selectors import get_location_subscribers


@shared_task
def send_new_review_notifications(review_id: int) -> None:
    try:
        review = Review.objects.select_related('author', 'location').get(pk=review_id)
    except Review.DoesNotExist:
        return

    subscribers = get_location_subscribers(review.location)

    recipient_list = [
        subscription.user.email
        for subscription in subscribers
        if subscription.user.email and subscription.user_id != review.author_id
    ]

    if not recipient_list:
        return

    subject = f'New review for location "{review.location.name}"'
    message = (
        f'For location "{review.location.name}" added a new review.\n\n'
        f'Author: {review.author.username}\n'
        f'Rating: {review.rating}/5\n'
        f'Comment:\n{review.text}\n'
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=recipient_list,
        fail_silently=False,
    )