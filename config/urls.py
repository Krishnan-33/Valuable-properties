"""Root URL configuration for Valuable Properties."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('properties/', include('properties.urls')),
    path('projects/', include('projects.urls')),
    path('contact/', include('enquiries.urls')),
]
