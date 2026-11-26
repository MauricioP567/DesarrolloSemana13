from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone

from .models import Libro, Prestamo, PerfilUsuario
from .serializers import (
    LibroSerializer, PrestamoSerializer,
    PerfilPublicoSerializer, PerfilPrivadoSerializer
)
from .filters import LibroFilter
from .pagination import LibroPagination, PrestamoLimitPagination
from .permissions import EsAdminOBibliotecario, EsAdminSolo, EsPropietarioOAdmin, PuedeCrearPrestamo
from .throttles import BurstRateThrottle


class LibroViewSet(viewsets.ModelViewSet):
    queryset = Libro.objects.select_related('autor', 'categoria').all()
    serializer_class = LibroSerializer
    pagination_class = LibroPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = LibroFilter
    search_fields = ['titulo', 'autor__nombre', 'isbn']
    ordering_fields = ['titulo', 'anio', 'stock']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update']:
            return [EsAdminOBibliotecario()]
        if self.action == 'destroy':
            return [EsAdminSolo()]
        return []

    def get_throttles(self):
        if self.action == 'list':
            return [BurstRateThrottle()]
        return super().get_throttles()


class PrestamoViewSet(viewsets.ModelViewSet):
    queryset = Prestamo.objects.select_related('usuario', 'libro').all()
    serializer_class = PrestamoSerializer
    pagination_class = PrestamoLimitPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['estado', 'usuario', 'libro']
    ordering_fields = ['fecha_prestamo', 'fecha_devolucion']

    def get_permissions(self):
        if self.action in ['create']:
            return [EsAdminOBibliotecario(), PuedeCrearPrestamo()]
        if self.action in ['devolver']:
            return [EsAdminOBibliotecario()]
        return [EsPropietarioOAdmin()]

    def perform_create(self, serializer):
        libro = serializer.validated_data['libro']
        libro.stock -= 1
        libro.save()
        serializer.save()

    @action(detail=True, methods=['post'])
    def devolver(self, request, pk=None):
        prestamo = self.get_object()
        if prestamo.estado == 'devuelto':
            return Response({'detail': 'El préstamo ya fue devuelto.'},
                            status=status.HTTP_400_BAD_REQUEST)
        prestamo.estado = 'devuelto'
        prestamo.fecha_retorno = timezone.now().date()
        prestamo.libro.stock += 1
        prestamo.libro.save()
        prestamo.save()
        return Response(PrestamoSerializer(prestamo).data)

    @action(detail=False, methods=['get'])
    def vencidos(self, request):
        hoy = timezone.now().date()
        qs = self.queryset.filter(estado='activo', fecha_devolucion__lt=hoy)
        page = self.paginate_queryset(qs)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class PerfilViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PerfilUsuario.objects.select_related('user').all()

    def get_serializer_class(self):
        if self.request.user.is_authenticated:
            return PerfilPrivadoSerializer
        return PerfilPublicoSerializer

    def get_permissions(self):
        if self.action == 'list':
            return [IsAuthenticated()]
        return []

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def perfil(self, request):
        perfil, _ = PerfilUsuario.objects.get_or_create(user=request.user)
        return Response(PerfilPrivadoSerializer(perfil).data)