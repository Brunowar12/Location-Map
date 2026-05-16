from rest_framework import serializers
from .models import Category, Location


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'slug')


class LocationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer."""
    category = CategorySerializer(read_only=True)
    created_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Location
        fields = (
            'id',
            'name',
            'category',
            'latitude',
            'longitude',
            'average_rating',
            'reviews_count',
            'popularity_score',
            'created_by',
            'created_at',
        )


class LocationDetailSerializer(serializers.ModelSerializer):
    """Full serializer."""
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True,
        required=False,
        allow_null=True
    )
    created_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Location
        fields = (
            'id',
            'name',
            'description',
            'category',
            'category_id',
            'latitude',
            'longitude',
            'image',
            'average_rating',
            'reviews_count',
            'popularity_score',
            'created_by',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'average_rating',
            'reviews_count',
            'popularity_score',
            'created_by',
            'created_at',
            'updated_at',
        )

    def validate_latitude(self, value):
        if not (-90 <= value <= 90):
            raise serializers.ValidationError(
                'Latitude should be between -90 to 90.'
            )
        return value

    def validate_longitude(self, value):
        if not (-180 <= value <= 180):
            raise serializers.ValidationError(
                'Longitude should be between -180 to 180.'
            )
        return value