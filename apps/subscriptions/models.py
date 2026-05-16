from django.conf import settings
from django.db import models

from apps.locations.models import Location


class Subscription(models.Model):
    """Represents a user's subscription to location review notifications."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='User',
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Location',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Subscription'
        verbose_name_plural = 'Subscriptions'
        ordering = ('-created_at',)
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'location'),
                name='unique_user_location_subscription',
            )
        ]

    def __str__(self):
        return f'{self.user} -> {self.location}'