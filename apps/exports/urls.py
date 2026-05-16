from django.urls import path

from .views import LocationExportView

urlpatterns = [
    path('locations/export/', LocationExportView.as_view(), name='locations-export'),
]