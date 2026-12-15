"""Serve development assets from the active test media directory, even with DEBUG=False."""
from django.conf import settings
from django.contrib.staticfiles.views import serve as static_file
from django.urls import path
from django.views.static import serve

from bakerydemo.urls import urlpatterns as site


def media(request, path):
    return serve(request, path, document_root=settings.MEDIA_ROOT)


urlpatterns = [
    path('static/<path:path>', static_file, {'insecure': True}),
    path('media/<path:path>', media),
] + site
