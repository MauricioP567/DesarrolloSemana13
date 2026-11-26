from rest_framework import permissions


class EsAdminOBibliotecario(permissions.BasePermission):
    """Permite CRUD solo a admin/bibliotecario."""
    message = 'Solo admin o bibliotecario pueden realizar esta acción.'

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if not request.user.is_authenticated:
            return False
        if request.user.is_staff:
            return True
        return getattr(request.user, 'perfil', None) and \
               request.user.perfil.tipo == 'bibliotecario'


class EsAdminSolo(permissions.BasePermission):
    message = 'Solo administradores.'

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_staff


class EsPropietarioOAdmin(permissions.BasePermission):
    """Para préstamos: el dueño o admin."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_staff or obj.usuario == request.user


class PuedeCrearPrestamo(permissions.BasePermission):
    """Custom: verifica límite de 5 préstamos al crear."""

    def has_permission(self, request, view):
        if view.action != 'create':
            return True
        if not request.user.is_authenticated:
            return False
        if request.user.is_staff:
            return True
        return request.user.prestamos.filter(estado='activo').count() < 5