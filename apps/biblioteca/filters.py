# filters.py
import django_filters
from .models import Libro

class LibroFilter(django_filters.FilterSet):
    anio__gte = django_filters.NumberFilter(field_name='anio', lookup_expr='gte')
    anio__lte = django_filters.NumberFilter(field_name='anio', lookup_expr='lte')
    disponible = django_filters.BooleanFilter(method='filtrar_disponible')

    class Meta:
        model = Libro
        fields = ['categoria__nombre', 'editorial', 'anio__gte', 'anio__lte']

    def filtrar_disponible(self, queryset, name, value):
        if value is True:
            return queryset.filter(stock__gt=0)
        if value is False:
            return queryset.filter(stock=0)
        return queryset