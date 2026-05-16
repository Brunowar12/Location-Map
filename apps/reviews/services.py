from django.core.cache import cache
from django.db.models import Avg, Count

from apps.locations.models import Location
from .models import Review, ReviewVote


class ReviewService:
    @staticmethod
    def create_review(*, location: Location, author, validated_data: dict) -> Review:
        return Review.objects.create(
            location=location,
            author=author,
            **validated_data,
        )

    @staticmethod
    def update_review(*, review: Review, validated_data: dict) -> Review:
        for attr, value in validated_data.items():
            setattr(review, attr, value)
        review.save()
        return review

    @staticmethod
    def delete_review(*, review: Review) -> None:
        review.delete()

    @staticmethod
    def invalidate_location_cache(location_id: int) -> None:
        cache.delete('locations_list')
        cache.delete(f'location_{location_id}')

    @staticmethod
    def recalculate_location_metrics(location: Location) -> None:
        stats = location.reviews.aggregate(
            avg_rating=Avg('rating'),
            total_reviews=Count('id'),
        )

        location.average_rating = stats['avg_rating'] or 0
        location.reviews_count = stats['total_reviews'] or 0
        location.save(update_fields=['average_rating', 'reviews_count'])

        location.update_popularity()


class ReviewVoteService:
    @staticmethod
    def vote(*, review: Review, user, value: str) -> ReviewVote:
        vote, created = ReviewVote.objects.update_or_create(
            review=review,
            user=user,
            defaults={'value': value},
        )

        ReviewVoteService.sync_review_counters(review)
        return vote

    @staticmethod
    def sync_review_counters(review: Review) -> None:
        review.likes_count = review.votes.filter(value=ReviewVote.LIKE).count()
        review.dislikes_count = review.votes.filter(value=ReviewVote.DISLIKE).count()
        review.save(update_fields=['likes_count', 'dislikes_count'])