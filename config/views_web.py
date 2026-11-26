from django.shortcuts import render

def home(request):
    return render(request, 'home.html')

def catalogo_biblioteca(request):
    return render(request, 'biblioteca/catalogo.html')

def dashboard_biblioteca(request):
    return render(request, 'biblioteca/dashboard.html')

def catalogo_ecommerce(request):
    return render(request, 'ecommerce/catalogo.html')

def carrito_view(request):
    return render(request, 'ecommerce/carrito.html')