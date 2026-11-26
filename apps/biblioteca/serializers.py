from rest_framework import serializers
from django.utils import timezone
from .models import Autor, Categoria, Libro, PerfilUsuario, Prestamo


# ---------- AUTOR ----------
class AutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Autor
        fields = ['id', 'nombre', 'nacionalidad', 'biografia']


# ---------- CATEGORIA ----------
class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre', 'descripcion']


# ---------- LIBRO ----------
class LibroSerializer(serializers.HyperlinkedModelSerializer):
    autor = AutorSerializer(read_only=True)
    autor_id = serializers.PrimaryKeyRelatedField(
        queryset=Autor.objects.all(), source='autor', write_only=True
    )
    categoria = CategoriaSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(), source='categoria', write_only=True
    )
    disponible = serializers.BooleanField(read_only=True)
    ubicacion = serializers.CharField(read_only=True)
    url = serializers.HyperlinkedIdentityField(view_name='libro-detail')

    class Meta:
        model = Libro
        fields = [
            'url', 'id', 'isbn', 'titulo', 'autor', 'autor_id',
            'editorial', 'anio', 'categoria', 'categoria_id',
            'stock', 'disponible', 'ubicacion', 'portada', 'fecha_creacion',
        ]


# ---------- PERFIL USUARIO (diferenciado) ----------
class PerfilPublicoSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(source='user.get_full_name', read_only=True)
    class Meta:
        model = PerfilUsuario
        fields = ['id', 'nombre', 'tipo', 'carrera']


class PerfilPrivadoSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    nombre = serializers.CharField(source='user.get_full_name', read_only=True)
    prestamos_activos = serializers.SerializerMethodField()

    class Meta:
        model = PerfilUsuario
        fields = ['id', 'nombre', 'email', 'telefono', 'tipo', 'carrera',
                  'carnet', 'prestamos_activos']

    def get_prestamos_activos(self, obj):
        return obj.user.prestamos.filter(estado='activo').count()


# ---------- PRESTAMO ----------
class PrestamoSerializer(serializers.ModelSerializer):
    libro_titulo = serializers.CharField(source='libro.titulo', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.username', read_only=True)
    dias_restantes = serializers.IntegerField(read_only=True)
    multa = serializers.FloatField(read_only=True)

    class Meta:
        model = Prestamo
        fields = [
            'id', 'usuario', 'usuario_nombre', 'libro', 'libro_titulo',
            'fecha_prestamo', 'fecha_devolucion', 'estado',
            'dias_restantes', 'multa',
        ]
        read_only_fields = ['fecha_prestamo']

    def validate(self, attrs):
        usuario = attrs.get('usuario')
        libro = attrs.get('libro')

        # No más de 5 préstamos activos
        if usuario.prestamos.filter(estado='activo').count() >= 5:
            raise serializers.ValidationError(
                'El usuario ya tiene 5 préstamos activos (límite máximo).'
            )

        # Libro debe tener stock
        if libro.stock <= 0:
            raise serializers.ValidationError('No hay stock disponible del libro.')

        # Fecha devolución futura
        if attrs.get('fecha_devolucion') and attrs['fecha_devolucion'] <= timezone.now().date():
            raise serializers.ValidationError('La fecha de devolución debe ser futura.')

        return attrs