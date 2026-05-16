from rest_framework import serializers

from .models import Subscription


class SubscriptionSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    location = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Subscription
        fields = ('id', 'user', 'location', 'created_at')
        read_only_fields = ('id', 'user', 'location', 'created_at')