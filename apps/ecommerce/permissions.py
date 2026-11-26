from rest_framework import permissions
from .models import Orden

class EsPropietarioOAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_staff or getattr(obj, 'usuario', None) == request.user


class EsCompradorVerificado(permissions.BasePermission):
    message = 'Solo puedes reseñar productos que hayas comprado.'

    def has_permission(self, request, view):
        if view.action != 'create':
            return True
        producto_id = request.data.get('producto')
        return Orden.objects.filter(
            usuario=request.user,
            estado__in=['pagada', 'enviada', 'entregada']
        ).filter(items__contains=[{'producto_id': int(producto_id)}]).exists()