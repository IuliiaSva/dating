# config/api_urls.py
from django.urls import path
from profiles.api_views import InteractAPI

urlpatterns = [
    path('interact/', InteractAPI.as_view(), name='api-interact'),
]
