from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (ProductoViewSet, CarritoViewSet, OrdenViewSet, ResenaViewSet)

router = DefaultRouter()
router.register(r'productos', ProductoViewSet, basename='producto')
router.register(r'carrito', CarritoViewSet, basename='carrito')
router.register(r'ordenes', OrdenViewSet, basename='orden')
router.register(r'resenas', ResenaViewSet, basename='resena')

urlpatterns = [
    path('', include(router.urls)),
]