from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

User = get_user_model()


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Name')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='Slug')

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ('name',)

    def __str__(self):
        return self.name


class Location(models.Model):
    """
    Represents a user-created location displayed on the popularity map.
    Popularity is based on rating and review activity.
    """
    name = models.CharField(max_length=255, verbose_name='Name')
    description = models.TextField(blank=True, verbose_name='Description')
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='locations',
        verbose_name='Category'
    )
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        verbose_name='Latitude',
        validators=[MinValueValidator(-90), MaxValueValidator(90)]
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        verbose_name='Longitude',
        validators=[MinValueValidator(-180), MaxValueValidator(180)]
    )
    image = models.ImageField(
        upload_to='locations/',
        blank=True,
        null=True,
        verbose_name='Photo'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='locations',
        verbose_name='Author'
    )

    # Rating (automatically calc)
    average_rating = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0.00,
        verbose_name='Avg rating'
    )
    reviews_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Reviews count'
    )

    # Popularity = rating + reviews count
    popularity_score = models.FloatField(
        default=0.0,
        verbose_name='Popularity',
        db_index=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Location'
        verbose_name_plural = 'Locations'
        ordering = ('-popularity_score',)

    def __str__(self):
        return self.name

    def update_popularity(self):
        """
        Recalculate the popularity score using the average rating
        and the number of reviews.
        """
        self.popularity_score = ((self.average_rating / 5) * 0.7 + (min(self.reviews_count, 100) / 100) * 0.3) * 5
        self.save(update_fields=['popularity_score'])