from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LibroViewSet, PrestamoViewSet, PerfilViewSet

router = DefaultRouter()
router.register(r'libros', LibroViewSet, basename='libro')
router.register(r'prestamos', PrestamoViewSet, basename='prestamo')
router.register(r'usuarios', PerfilViewSet, basename='usuario')

urlpatterns = [
    path('', include(router.urls)),
]