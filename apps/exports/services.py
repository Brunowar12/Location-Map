from apps.locations.models import Location
from .strategies import CSVExportStrategy, JSONExportStrategy


class ExportService:
    STRATEGIES = {
        'csv': CSVExportStrategy(),
        'json': JSONExportStrategy(),
    }

    @staticmethod
    def get_locations_data(queryset) -> list[dict]:
        return list(
            queryset.select_related('category', 'created_by').values(
                'id',
                'name',
                'description',
                'latitude',
                'longitude',
                'average_rating',
                'reviews_count',
                'popularity_score',
                'created_at',
                'updated_at',
                'category__id',
                'category__name',
                'category__slug',
                'created_by__id',
                'created_by__username',
                'created_by__email',
            )
        )

    @classmethod
    def export_locations(cls, queryset, export_format: str):
        strategy = cls.STRATEGIES.get(export_format)

        if not strategy:
            raise ValueError('Unsupported export format.')

        data = cls.get_locations_data(queryset)
        file_content = strategy.export(data)

        return {
            'content': file_content,
            'content_type': strategy.content_type,
            'file_extension': strategy.file_extension,
        }