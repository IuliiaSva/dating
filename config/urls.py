# config/urls.py

from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Настройка представлений Swagger/OpenAPI
schema_view = get_schema_view(
   openapi.Info(
      title="Dating Site API",
      default_version='v1',
      description="API для сайта знакомств, включая взаимодействие (лайки/дизлайки) и мэтчи.",
      contact=openapi.Contact(email="contact@example.com"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('profiles/', include('profiles.urls')), # Ваши существующие Django Views

    # Маршруты для API
    path('api/v1/', include('config.api_urls')),

    # Маршруты для документации Swagger UI и Redoc
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]
