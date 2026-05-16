from django.db.models import Q
from django.http import HttpResponse
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.locations.filters import LocationFilter
from apps.locations.selectors import get_all_locations
from .services import ExportService


class LocationExportView(APIView):
    permission_classes = (AllowAny,)

    def get_queryset(self, request):
        queryset = get_all_locations()

        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )

        filterset = LocationFilter(request.query_params, queryset=queryset)
        if filterset.is_valid():
            queryset = filterset.qs

        ordering = request.query_params.get('ordering', '-popularity_score')
        allowed_orderings = (
            'popularity_score', '-popularity_score',
            'average_rating', '-average_rating',
            'created_at', '-created_at',
            'name', '-name',
        )
        if ordering in allowed_orderings:
            queryset = queryset.order_by(ordering)

        return queryset

    def get(self, request):
        export_format = request.query_params.get('export_format', 'json').lower()

        try:
            export_result = ExportService.export_locations(
                queryset=self.get_queryset(request),
                export_format=export_format,
            )
        except ValueError:
            return Response(
                {'detail': 'Supported formats: csv, json.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        response = HttpResponse(
            export_result['content'],
            content_type=export_result['content_type'],
        )
        response['Content-Disposition'] = (
            f'attachment; filename="locations_export.{export_result["file_extension"]}"'
        )
        return response