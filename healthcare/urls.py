from django.contrib import admin
from django.urls import include, path
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def api_root(request):
    """Landing page that lists the available endpoints."""
    return Response(
        {
            "name": "Healthcare Backend API",
            "auth": "Send 'Authorization: Bearer <access_token>' on every endpoint except register and login.",
            "endpoints": {
                "register": "POST /api/auth/register/",
                "login": "POST /api/auth/login/",
                "refresh_token": "POST /api/auth/token/refresh/",
                "patients": "GET, POST /api/patients/  |  GET, PUT, DELETE /api/patients/<id>/",
                "doctors": "GET, POST /api/doctors/  |  GET, PUT, DELETE /api/doctors/<id>/",
                "mappings": "GET, POST /api/mappings/  |  GET /api/mappings/<patient_id>/  |  DELETE /api/mappings/<id>/",
                "admin": "/admin/",
            },
        }
    )


urlpatterns = [
    path("", api_root, name="api-root"),
    path("api/", api_root),
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/patients/", include("apps.patients.urls")),
    path("api/doctors/", include("apps.doctors.urls")),
    path("api/mappings/", include("apps.mappings.urls")),
]
