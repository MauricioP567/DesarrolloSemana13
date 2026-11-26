from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Autor(models.Model):
    nombre = models.CharField(max_length=150)
    nacionalidad = models.CharField(max_length=80, blank=True)
    biografia = models.TextField(blank=True)

    class Meta:
        ordering = ['nombre']
        verbose_name_plural = 'Autores'

    def __str__(self):
        return self.nombre


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Libro(models.Model):
    isbn = models.CharField(max_length=20, unique=True)
    titulo = models.CharField(max_length=200)
    autor = models.ForeignKey(Autor, on_delete=models.CASCADE, related_name='libros')
    editorial = models.CharField(max_length=120)
    anio = models.PositiveIntegerField()
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='libros')
    stock = models.PositiveIntegerField(default=0)
    estante = models.CharField(max_length=20, blank=True)
    piso = models.CharField(max_length=10, blank=True)
    portada = models.ImageField(upload_to='portadas/', blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_creacion']

    @property
    def disponible(self):
        return self.stock > 0

    @property
    def ubicacion(self):
        return f"Estante {self.estante}, Piso {self.piso}".strip(', ')

    def __str__(self):
        return f"{self.titulo} ({self.anio})"


class PerfilUsuario(models.Model):
    TIPO_CHOICES = [
        ('estudiante', 'Estudiante'),
        ('docente', 'Docente'),
        ('investigador', 'Investigador'),
        ('bibliotecario', 'Bibliotecario'),
        ('admin', 'Administrador'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='estudiante')
    carrera = models.CharField(max_length=120, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    carnet = models.CharField(max_length=20, unique=True, blank=True, null=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.get_tipo_display()}"


class Prestamo(models.Model):
    ESTADO_CHOICES = [
        ('activo', 'Activo'),
        ('devuelto', 'Devuelto'),
        ('vencido', 'Vencido'),
    ]
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='prestamos')
    libro = models.ForeignKey(Libro, on_delete=models.CASCADE, related_name='prestamos')
    fecha_prestamo = models.DateField(auto_now_add=True)
    fecha_devolucion = models.DateField()
    fecha_retorno = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='activo')

    class Meta:
        ordering = ['-fecha_prestamo']

    @property
    def dias_restantes(self):
        if self.estado == 'devuelto':
            return 0
        return (self.fecha_devolucion - timezone.now().date()).days

    @property
    def multa(self):
        if self.estado == 'devuelto' or self.dias_restantes >= 0:
            return 0
        return abs(self.dias_restantes) * 2.00

    def __str__(self):
        return f"{self.usuario.username} - {self.libro.titulo}"