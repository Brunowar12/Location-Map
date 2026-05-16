from django.urls import path
from .views import (
    LocationListCreateView,
    LocationRetrieveUpdateDestroyView,
    CategoryListCreateView,
)

urlpatterns = [
    path('', LocationListCreateView.as_view(), name='location-list'),
    path('<int:pk>/', LocationRetrieveUpdateDestroyView.as_view(), name='location-detail'),
    path('categories/', CategoryListCreateView.as_view(), name='category-list'),
]