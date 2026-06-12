from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.http import JsonResponse

# Health check endpoint
def health_check(request):
    return JsonResponse({"status": "ok", "message": "Backend is running"})

# Simple ping endpoint (minimal response)
def ping(request):
    return JsonResponse({"ping": "pong"})

api_urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('ping/', ping, name='ping'),
    path('', include('users.urls')),
    path('requests/', include('bb_requests.urls')),
    path('notifications/', include('notifications.urls')),
    path('donors/', include('donors.urls')),
]

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(api_urlpatterns)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)