from django.contrib.auth import get_user_model
from .models import Location, Category

User = get_user_model()


class LocationService:

    @staticmethod
    def create_location(validated_data: dict, user: User) -> Location:
        return Location.objects.create(
            created_by=user,
            **validated_data
        )

    @staticmethod
    def update_location(instance: Location, validated_data: dict) -> Location:
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

    @staticmethod
    def delete_location(instance: Location) -> None:
        instance.delete()


class CategoryService:

    @staticmethod
    def create_category(validated_data: dict) -> Category:
        return Category.objects.create(**validated_data)