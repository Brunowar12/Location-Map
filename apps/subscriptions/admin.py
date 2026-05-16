from django.contrib import admin

from .models import Subscription


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'location', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'user__email', 'location__name')