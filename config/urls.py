from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from .views_web import home, catalogo_biblioteca, dashboard_biblioteca, catalogo_ecommerce, carrito_view

urlpatterns = [
    path('admin/', admin.site.urls),

    # --------- API BIBLIOTECA ---------
    path('api/', include('apps.biblioteca.urls')),

    # --------- API ECOMMERCE ---------
    path('api/ecommerce/', include('apps.ecommerce.urls')),

    # --------- Autenticación ---------
    path('api/auth/token/', obtain_auth_token, name='api_token_auth'),
    path('api/auth/jwt/', TokenObtainPairView.as_view(), name='jwt_token'),
    path('api/auth/jwt/refresh/', TokenRefreshView.as_view(), name='jwt_refresh'),
    path('api-auth/', include('rest_framework.urls')),

    # --------- Documentación ---------
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # --------- INTERFAZ WEB ---------
    path('', home, name='home'),
    path('biblioteca/', catalogo_biblioteca, name='catalogo_biblioteca'),
    path('biblioteca/dashboard/', dashboard_biblioteca, name='dashboard_biblioteca'),
    path('tienda/', catalogo_ecommerce, name='catalogo_ecommerce'),
    path('tienda/carrito/', carrito_view, name='carrito'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)