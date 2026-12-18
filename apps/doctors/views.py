from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.common.permissions import IsCreatorOrReadOnly

from .models import Doctor
from .serializers import DoctorSerializer


class DoctorViewSet(viewsets.ModelViewSet):
    """
    Doctors are a shared directory: every authenticated user can list/view them,
    but only the user who created a doctor can update or delete it.
    """

    queryset = Doctor.objects.select_related("created_by")
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated, IsCreatorOrReadOnly]
    http_method_names = ["get", "post", "put", "delete", "head", "options"]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
