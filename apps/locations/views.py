from django.core.cache import cache
from django.db.models import Q
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import LocationFilter
from .models import Category
from .permissions import IsOwnerOrReadOnly
from .selectors import get_all_locations, get_location_by_id, get_all_categories
from .serializers import (
    LocationListSerializer,
    LocationDetailSerializer,
    CategorySerializer,
)
from .services import LocationService, CategoryService

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

LOCATIONS_CACHE_KEY = 'locations_list'
LOCATIONS_CACHE_TTL = 60 * 5  # 5 min


class LocationListCreateView(APIView):
    permission_classes = (IsAuthenticatedOrReadOnly,)
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def _get_filtered_queryset(self, request):
        queryset = get_all_locations()

        # Name and description search
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )

        # Filter by django filter
        filterset = LocationFilter(request.query_params, queryset=queryset)
        if filterset.is_valid():
            queryset = filterset.qs

        # Sorting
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
        # Cache only for no parms requests
        use_cache = not request.query_params

        if use_cache:
            cached = cache.get(LOCATIONS_CACHE_KEY)
            if cached:
                return Response(cached, status=status.HTTP_200_OK)

        queryset = self._get_filtered_queryset(request)
        serializer = LocationListSerializer(queryset, many=True)

        if use_cache:
            cache.set(LOCATIONS_CACHE_KEY, serializer.data, LOCATIONS_CACHE_TTL)

        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = LocationDetailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        location = LocationService.create_location(
            validated_data=serializer.validated_data,
            user=request.user
        )
        cache.delete(LOCATIONS_CACHE_KEY)
        return Response(
            LocationDetailSerializer(location).data,
            status=status.HTTP_201_CREATED
        )


class LocationRetrieveUpdateDestroyView(APIView):
    permission_classes = (IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly)
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def _get_object(self, pk):
        try:
            location = get_location_by_id(pk)
        except Exception:
            raise NotFound('Location not found.')
        self.check_object_permissions(self.request, location)
        return location

    def get(self, request, pk):
        cache_key = f'location_{pk}'
        cached = cache.get(cache_key)
        if cached:
            return Response(cached, status=status.HTTP_200_OK)

        location = self._get_object(pk)
        serializer = LocationDetailSerializer(location)
        cache.set(cache_key, serializer.data, LOCATIONS_CACHE_TTL)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        location = self._get_object(pk)
        serializer = LocationDetailSerializer(
            location,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        updated = LocationService.update_location(location, serializer.validated_data)

        # Cache invalidation
        cache.delete(f'location_{pk}')
        cache.delete(LOCATIONS_CACHE_KEY)

        return Response(
            LocationDetailSerializer(updated).data,
            status=status.HTTP_200_OK
        )

    def delete(self, request, pk):
        location = self._get_object(pk)
        LocationService.delete_location(location)

        cache.delete(f'location_{pk}')
        cache.delete(LOCATIONS_CACHE_KEY)

        return Response(status=status.HTTP_204_NO_CONTENT)


class CategoryListCreateView(APIView):
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def get(self, request):
        categories = get_all_categories()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        self.permission_classes = (IsAdminUser,)
        self.check_permissions(request)
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = CategoryService.create_category(serializer.validated_data)
        return Response(
            CategorySerializer(category).data,
            status=status.HTTP_201_CREATED
        )