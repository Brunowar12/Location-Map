from django.contrib import admin

from .models import Review, ReviewVote


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'location',
        'author',
        'rating',
        'likes_count',
        'dislikes_count',
        'created_at',
    )
    list_filter = ('rating', 'created_at')
    search_fields = ('text', 'author__username', 'location__name')


@admin.register(ReviewVote)
class ReviewVoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'review', 'user', 'value', 'created_at')
    list_filter = ('value', 'created_at')
    search_fields = ('user__username', 'review__location__name')