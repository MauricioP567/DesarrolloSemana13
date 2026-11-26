from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(blank=True)
    imagen = models.ImageField(upload_to='categorias/', blank=True, null=True)

    def __str__(self):
        return self.nombre


class Vendedor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='vendedor')
    nombre_tienda = models.CharField(max_length=120)
    ruc = models.CharField(max_length=11, blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre_tienda


class Producto(models.Model):
    sku = models.CharField(max_length=40, unique=True)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    marca = models.CharField(max_length=80)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='productos')
    vendedor = models.ForeignKey(Vendedor, on_delete=models.CASCADE,
                                 related_name='productos', null=True, blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.PositiveIntegerField(default=0)  # %
    stock = models.PositiveIntegerField(default=0)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    especificaciones = models.JSONField(default=dict, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    @property
    def precio_con_descuento(self):
        if self.descuento:
            return round(float(self.precio) * (1 - self.descuento / 100), 2)
        return float(self.precio)

    @property
    def disponible(self):
        return self.stock > 0

    @property
    def rating_promedio(self):
        resenas = self.resenas.all()
        if not resenas:
            return 0
        return round(sum(r.calificacion for r in resenas) / resenas.count(), 2)

    def __str__(self):
        return f"{self.nombre} ({self.marca})"


class Carrito(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='carrito')
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    @property
    def items(self):
        return self.items_carrito.select_related('producto').all()

    @property
    def subtotal(self):
        return sum(i.subtotal for i in self.items)

    @property
    def cantidad_items(self):
        return sum(i.cantidad for i in self.items)


class ItemCarrito(models.Model):
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, related_name='items_carrito')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)

    @property
    def subtotal(self):
        return self.producto.precio_con_descuento * self.cantidad


class Orden(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('pagada', 'Pagada'),
        ('enviada', 'Enviada'),
        ('entregada', 'Entregada'),
        ('cancelada', 'Cancelada'),
    ]
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ordenes')
    items = models.JSONField(default=list)  # snapshot
    direccion_envio = models.CharField(max_length=250)
    metodo_pago = models.CharField(max_length=50)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    total = models.DecimalField(max_digits=10, decimal_places=2)
    numero_seguimiento = models.CharField(max_length=40, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_creacion']


class Resena(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resenas')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='resenas')
    calificacion = models.PositiveSmallIntegerField()
    titulo = models.CharField(max_length=150)
    comentario = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'producto')