from rest_framework import generics, permissions
from apps.accounts.permissions import IsAdmin, IsAdminOrDoctor, IsPatient, IsSelfOrAdmin
from .models import Patient
from .serializers import PatientSerializer, PatientCreateSerializer, PatientUpdateSerializer


class PatientListView(generics.ListAPIView):
    """
    GET /api/patients/
    Admin & Doctors can see all patients.
    """
    serializer_class   = PatientSerializer
    permission_classes = [IsAdminOrDoctor]

    def get_queryset(self):
        qs = Patient.objects.select_related('user')
        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(
                user__first_name__icontains=search
            ) | qs.filter(
                user__last_name__icontains=search
            ) | qs.filter(
                user__email__icontains=search
            )
        return qs


class PatientCreateView(generics.CreateAPIView):
    """POST /api/patients/  → admin only."""
    serializer_class   = PatientCreateSerializer
    permission_classes = [IsAdmin]


class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/patients/<pk>/  → admin or doctor
    PUT    /api/patients/<pk>/  → admin only
    DELETE /api/patients/<pk>/  → admin only
    """
    queryset = Patient.objects.select_related('user')

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return PatientCreateSerializer
        return PatientSerializer

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsAdmin()]
        return [IsAdminOrDoctor()]


class MyPatientProfileView(generics.RetrieveUpdateAPIView):
    """
    GET/PUT /api/patients/me/
    Patient views and updates their own profile.
    """
    permission_classes = [IsPatient]

    def get_object(self):
        return self.request.user.patient_profile

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return PatientUpdateSerializer
        return PatientSerializer
