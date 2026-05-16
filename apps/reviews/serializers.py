from rest_framework import serializers

from apps.locations.models import Location
from .models import Review, ReviewVote


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)
    location_id = serializers.PrimaryKeyRelatedField(
        queryset=Location.objects.all(),
        source='location',
        write_only=True,
        required=False,
    )

    class Meta:
        model = Review
        fields = (
            'id',
            'location_id',
            'location',
            'author',
            'text',
            'rating',
            'likes_count',
            'dislikes_count',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'id',
            'location',
            'author',
            'likes_count',
            'dislikes_count',
            'created_at',
            'updated_at',
        )

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError('Rating should be between 1 to 5.')
        return value

    def validate(self, attrs):
        request = self.context['request']

        if request.method == 'POST':
            location = self.context.get('location')
            if location is None:
                raise serializers.ValidationError({'location': 'Location does not send.'})

            if Review.objects.filter(location=location, author=request.user).exists():
                raise serializers.ValidationError(
                    {'detail': 'You are already left a rewiew for this location.'}
                )

        return attrs


class ReviewVoteSerializer(serializers.Serializer):
    value = serializers.ChoiceField(choices=ReviewVote.VOTE_CHOICES)