from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404

from .models import (Categoria, Vendedor, Producto, Carrito,
                     ItemCarrito, Orden, Resena)
from .serializers import (CategoriaSerializer, VendedorSerializer,
                          ProductoSerializer, CarritoSerializer,
                          ItemCarritoSerializer, OrdenSerializer,
                          ResenaSerializer)
from .permissions import EsPropietarioOAdmin, EsCompradorVerificado


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.select_related('categoria', 'vendedor').all()
    serializer_class = ProductoSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['categoria__nombre', 'marca', 'disponible']
    search_fields = ['nombre', 'descripcion', 'marca', 'sku']
    ordering_fields = ['precio', 'fecha_creacion', 'nombre']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update']:
            return [IsAuthenticated()]
        if self.action == 'destroy':
            return [IsAdminUser()]
        return [IsAuthenticatedOrReadOnly()]

    @action(detail=True, methods=['get'], url_path='resenas')
    def resenas(self, request, pk=None):
        producto = self.get_object()
        qs = producto.resenas.all()
        return Response(ResenaSerializer(qs, many=True).data)


class CarritoViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = CarritoSerializer

    def _get_carrito(self, request):
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        return carrito

    def list(self, request):
        carrito = self._get_carrito(request)
        return Response(CarritoSerializer(carrito).data)

    @action(detail=False, methods=['post'])
    def agregar(self, request):
        carrito = self._get_carrito(request)
        producto = get_object_or_404(Producto, id=request.data.get('producto_id'))
        cantidad = int(request.data.get('cantidad', 1))
        if cantidad > producto.stock:
            return Response({'detail': 'Stock insuficiente.'}, status=400)
        item, created = ItemCarrito.objects.get_or_create(
            carrito=carrito, producto=producto, defaults={'cantidad': cantidad}
        )
        if not created:
            item.cantidad += cantidad
            item.save()
        return Response(CarritoSerializer(carrito).data)

    @action(detail=False, methods=['post'])
    def eliminar(self, request):
        carrito = self._get_carrito(request)
        ItemCarrito.objects.filter(carrito=carrito, producto_id=request.data.get('producto_id')).delete()
        return Response(CarritoSerializer(carrito).data)

    @action(detail=False, methods=['post'])
    def vaciar(self, request):
        carrito = self._get_carrito(request)
        carrito.items_carrito.all().delete()
        return Response(CarritoSerializer(carrito).data)




    

    @action(detail=False, methods=['post'])
    def checkout(self, request):
        carrito = self._get_carrito(request)
        if not carrito.items_carrito.exists():
            return Response({'detail': 'El carrito está vacío.'}, status=400)

        items_snapshot = [
            {
                'producto_id': i.producto.id,
                'nombre': i.producto.nombre,
                'precio': float(i.producto.precio_con_descuento),
                'cantidad': i.cantidad,
            }
            for i in carrito.items_carrito.all()
        ]
        total = sum(i.subtotal for i in carrito.items_carrito.all())
        orden = Orden.objects.create(
            usuario=request.user,
            items=items_snapshot,
            direccion_envio=request.data.get('direccion_envio', ''),
            metodo_pago=request.data.get('metodo_pago', 'tarjeta'),
            total=total,
        )
        carrito.items_carrito.all().delete()
        return Response(OrdenSerializer(orden).data, status=201)







class OrdenViewSet(viewsets.ModelViewSet):
    serializer_class = OrdenSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Orden.objects.all()
        return Orden.objects.filter(usuario=self.request.user)

    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        orden = self.get_object()
        if orden.estado != 'pendiente':
            return Response({'detail': 'Solo se puede cancelar si está pendiente.'}, status=400)
        orden.estado = 'cancelada'
        orden.save()
        return Response(OrdenSerializer(orden).data)

    @action(detail=False, methods=['get'])
    def mis_ordenes(self, request):
        qs = Orden.objects.filter(usuario=request.user)
        return Response(OrdenSerializer(qs, many=True).data)


class ResenaViewSet(viewsets.ModelViewSet):
    queryset = Resena.objects.select_related('usuario', 'producto').all()
    serializer_class = ResenaSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, EsCompradorVerificado]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

    def get_permissions(self):
        if self.action in ['destroy', 'update', 'partial_update']:
            return [IsAuthenticated(), EsPropietarioOAdmin()]
        return [IsAuthenticatedOrReadOnly(), EsCompradorVerificado()]