from rest_framework import serializers
from .models import (Categoria, Vendedor, Producto, Carrito, ItemCarrito,
                     Orden, Resena)


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre', 'descripcion', 'imagen']


class VendedorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendedor
        fields = ['id', 'nombre_tienda', 'ruc', 'activo']


class ProductoSerializer(serializers.ModelSerializer):
    categoria = CategoriaSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(), source='categoria', write_only=True
    )
    vendedor = serializers.HyperlinkedRelatedField(
        view_name='vendedor-detail', read_only=True
    )
    precio_con_descuento = serializers.FloatField(read_only=True)
    disponible = serializers.BooleanField(read_only=True)
    rating_promedio = serializers.FloatField(read_only=True)
    url = serializers.HyperlinkedIdentityField(view_name='producto-detail')

    class Meta:
        model = Producto
        fields = [
            'url', 'id', 'sku', 'nombre', 'descripcion', 'marca',
            'categoria', 'categoria_id', 'vendedor',
            'precio', 'descuento', 'precio_con_descuento',
            'stock', 'disponible', 'imagen', 'especificaciones',
            'rating_promedio', 'fecha_creacion',
        ]


class ItemCarritoSerializer(serializers.ModelSerializer):
    producto = ProductoSerializer(read_only=True)
    producto_id = serializers.PrimaryKeyRelatedField(
        queryset=Producto.objects.all(), source='producto', write_only=True
    )
    subtotal = serializers.FloatField(read_only=True)

    class Meta:
        model = ItemCarrito
        fields = ['id', 'producto', 'producto_id', 'cantidad', 'subtotal']


class CarritoSerializer(serializers.ModelSerializer):
    items = ItemCarritoSerializer(source='items_carrito', many=True, read_only=True)
    subtotal = serializers.FloatField(read_only=True)
    cantidad_items = serializers.IntegerField(read_only=True)

    class Meta:
        model = Carrito
        fields = ['id', 'usuario', 'items', 'subtotal', 'cantidad_items', 'fecha_creacion']


class OrdenSerializer(serializers.ModelSerializer):
    tiempo_estimado_entrega = serializers.SerializerMethodField()

    class Meta:
        model = Orden
        fields = [
            'id', 'usuario', 'items', 'direccion_envio', 'metodo_pago',
            'estado', 'total', 'numero_seguimiento',
            'fecha_creacion', 'tiempo_estimado_entrega',
        ]
        read_only_fields = ['numero_seguimiento']

    def get_tiempo_estimado_entrega(self, obj):
        from datetime import timedelta
        return (obj.fecha_creacion + timedelta(days=4)).date().isoformat()


class ResenaSerializer(serializers.ModelSerializer):
    es_compra_verificada = serializers.SerializerMethodField()

    class Meta:
        model = Resena
        fields = ['id', 'usuario', 'producto', 'calificacion', 'titulo',
                  'comentario', 'fecha_creacion', 'es_compra_verificada']
        read_only_fields = ['fecha_creacion', 'usuario']

    def get_es_compra_verificada(self, obj):
        return Orden.objects.filter(
            usuario=obj.usuario, estado__in=['pagada', 'enviada', 'entregada']
        ).filter(items__contains=[{'producto_id': obj.producto.id}]).exists()

    def validate_calificacion(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError('La calificación debe estar entre 1 y 5.')
        return value