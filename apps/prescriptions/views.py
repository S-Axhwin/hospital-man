from rest_framework import generics, permissions
from apps.accounts.permissions import IsAdmin, IsAdminOrDoctor, IsDoctor, IsPatient
from .models import Prescription
from .serializers import PrescriptionSerializer, PrescriptionCreateSerializer


class PrescriptionListView(generics.ListAPIView):
    """
    GET /api/prescriptions/
    - Admin: all
    - Doctor: their own prescriptions
    - Patient: their own prescriptions
    """
    serializer_class   = PrescriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs   = Prescription.objects.select_related(
            'appointment__doctor__user',
            'appointment__patient__user',
        ).prefetch_related('medications')

        if user.is_doctor:
            return qs.filter(appointment__doctor=user.doctor_profile)
        if user.is_patient:
            return qs.filter(appointment__patient=user.patient_profile)
        return qs  # Admin sees all


class PrescriptionCreateView(generics.CreateAPIView):
    """POST /api/prescriptions/ → Doctor creates a prescription."""
    serializer_class   = PrescriptionCreateSerializer
    permission_classes = [IsDoctor]

    def perform_create(self, serializer):
        # Ensure the doctor creating belongs to the appointment
        appointment = serializer.validated_data['appointment']
        if appointment.doctor != self.request.user.doctor_profile:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('You can only write prescriptions for your own appointments.')
        serializer.save()


class PrescriptionDetailView(generics.RetrieveUpdateAPIView):
    """
    GET  /api/prescriptions/<pk>/  → view
    PUT  /api/prescriptions/<pk>/  → doctor (their own) or admin
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs   = Prescription.objects.select_related(
            'appointment__doctor__user',
            'appointment__patient__user',
        ).prefetch_related('medications')

        if user.is_doctor:
            return qs.filter(appointment__doctor=user.doctor_profile)
        if user.is_patient:
            return qs.filter(appointment__patient=user.patient_profile)
        return qs

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return PrescriptionCreateSerializer
        return PrescriptionSerializer
