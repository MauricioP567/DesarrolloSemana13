import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from faker import Faker
from apps.biblioteca.models import Autor, Categoria, Libro, PerfilUsuario, Prestamo

fake = Faker('es_ES')

CATEGORIAS = ['Ingeniería', 'Ciencias', 'Literatura', 'Historia', 'Matemáticas', 'Tecnología']

class Command(BaseCommand):
    help = 'Pobla la base de datos con datos de prueba (Biblioteca)'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creando autores...')
        autores = [Autor.objects.create(
            nombre=fake.name(), nacionalidad=fake.country(),
            biografia=fake.paragraph()
        ) for _ in range(30)]

        self.stdout.write('Creando categorías...')
        cats = [Categoria.objects.create(nombre=c, descripcion=fake.sentence()) for c in CATEGORIAS]

        self.stdout.write('Creando libros...')
        libros = []
        for _ in range(150):
            libros.append(Libro(
                isbn=fake.isbn13(),
                titulo=fake.sentence(nb_words=4).replace('.', ''),
                autor=random.choice(autores),
                editorial=fake.company(),
                anio=random.randint(1990, 2024),
                categoria=random.choice(cats),
                stock=random.randint(0, 15),
                estante=f"E{random.randint(1, 20)}",
                piso=str(random.randint(1, 4)),
            ))
        Libro.objects.bulk_create(libros)

        self.stdout.write('Creando usuarios...')
        for i in range(20):
            username = f"user{i}"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': f'{username}@uncp.edu.pe',
                          'first_name': fake.first_name(),
                          'last_name': fake.last_name()}
            )
            if created:
                user.set_password('test1234')
                user.save()
                PerfilUsuario.objects.create(
                    user=user,
                    tipo=random.choice(['estudiante', 'docente', 'investigador']),
                    carrera=random.choice(['Ing. Sistemas', 'Ing. Civil', 'Medicina', 'Derecho']),
                    telefono=fake.phone_number()[:20],
                    carnet=f"2024{i:04d}",
                )

        self.stdout.write('Creando préstamos...')
        usuarios = User.objects.all()
        for _ in range(40):
            libro = random.choice(list(Libro.objects.all()))
            if libro.stock <= 0:
                continue
            fecha_dev = timezone.now().date() + timedelta(days=random.randint(-10, 20))
            estado = 'devuelto' if fecha_dev < timezone.now().date() else 'activo'
            Prestamo.objects.create(
                usuario=random.choice(usuarios),
                libro=libro,
                fecha_devolucion=fecha_dev,
                estado=estado,
            )
            if estado == 'activo':
                libro.stock -= 1
                libro.save()

        self.stdout.write(self.style.SUCCESS('✅ Datos de biblioteca creados.'))