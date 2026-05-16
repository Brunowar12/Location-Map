from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from apps.locations.models import Location


class Review(models.Model):
    """Represents a user review and rating for a specific location."""
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Location',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Author',
    )
    text = models.TextField(verbose_name='Comment')
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Rating',
    )
    likes_count = models.PositiveIntegerField(default=0, verbose_name='Like')
    dislikes_count = models.PositiveIntegerField(default=0, verbose_name='Dislike')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        ordering = ('-created_at',)
        constraints = [
            models.UniqueConstraint(
                fields=('location', 'author'),
                name='unique_review_per_location_per_author',
            )
        ]

    def __str__(self):
        return f'{self.author} -> {self.location} ({self.rating})'


class ReviewVote(models.Model):
    """Stores a like or dislike for a review made by a user."""
    LIKE = 'like'
    DISLIKE = 'dislike'

    VOTE_CHOICES = (
        (LIKE, 'Like'),
        (DISLIKE, 'Dislike'),
    )

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='votes',
        verbose_name='Review',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='review_votes',
        verbose_name='User',
    )
    value = models.CharField(
        max_length=10,
        choices=VOTE_CHOICES,
        verbose_name='Vote',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Vote for rewiew'
        verbose_name_plural = 'Votes for rewiews'
        constraints = [
            models.UniqueConstraint(
                fields=('review', 'user'),
                name='unique_vote_per_review_per_user',
            )
        ]

    def __str__(self):
        return f'{self.user} -> {self.review_id}: {self.value}'