from django.contrib import admin
from .models import Autor, Categoria, Libro, PerfilUsuario, Prestamo

@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'nacionalidad')
    search_fields = ('nombre',)

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre',)

@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'autor', 'categoria', 'stock', 'anio', 'disponible')
    list_filter = ('categoria', 'anio', 'editorial')
    search_fields = ('titulo', 'isbn', 'autor__nombre')
    readonly_fields = ('fecha_creacion',)

@admin.register(PerfilUsuario)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('user', 'tipo', 'carrera', 'carnet')
    list_filter = ('tipo',)

@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'libro', 'fecha_prestamo', 'fecha_devolucion', 'estado')
    list_filter = ('estado',)