from django.contrib import admin
from .models import Category, Location


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'category', 'average_rating',
        'reviews_count', 'popularity_score', 'created_by'
    )
    list_filter = ('category',)
    search_fields = ('name', 'description')
    readonly_fields = ('average_rating', 'reviews_count', 'popularity_score')