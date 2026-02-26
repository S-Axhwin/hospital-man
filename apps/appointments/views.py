from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin, IsAdminOrDoctor, IsDoctor, IsPatient
from .models import Appointment
from .serializers import (
    AppointmentSerializer, AppointmentCreateSerializer,
    AppointmentStatusUpdateSerializer, PatientAppointmentCreateSerializer
)


class AppointmentListView(generics.ListAPIView):
    """
    GET /api/appointments/
    - Admin: all appointments
    - Doctor: their own appointments
    - Patient: their own appointments
    Filter: ?status=pending&date=2025-01-01&doctor=<id>&patient=<id>
    """
    serializer_class   = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs   = Appointment.objects.select_related(
            'doctor__user', 'patient__user'
        )

        if user.is_admin:
            pass  # all appointments
        elif user.is_doctor:
            qs = qs.filter(doctor=user.doctor_profile)
        elif user.is_patient:
            qs = qs.filter(patient=user.patient_profile)

        # Filters
        appt_status = self.request.query_params.get('status')
        date        = self.request.query_params.get('date')
        doctor_id   = self.request.query_params.get('doctor')
        patient_id  = self.request.query_params.get('patient')

        if appt_status:
            qs = qs.filter(status=appt_status)
        if date:
            qs = qs.filter(date=date)
        if doctor_id and user.is_admin:
            qs = qs.filter(doctor__id=doctor_id)
        if patient_id and user.is_admin:
            qs = qs.filter(patient__id=patient_id)

        return qs


class AppointmentCreateView(generics.CreateAPIView):
    """POST /api/appointments/create/ → Admin creates any appointment."""
    serializer_class   = AppointmentCreateSerializer
    permission_classes = [IsAdmin]


class PatientBookAppointmentView(generics.CreateAPIView):
    """POST /api/appointments/book/ → Patient books their own appointment."""
    serializer_class   = PatientAppointmentCreateSerializer
    permission_classes = [IsPatient]

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user.patient_profile)


class AppointmentDetailView(generics.RetrieveAPIView):
    """GET /api/appointments/<pk>/"""
    serializer_class   = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs   = Appointment.objects.select_related('doctor__user', 'patient__user')
        if user.is_doctor:
            return qs.filter(doctor=user.doctor_profile)
        if user.is_patient:
            return qs.filter(patient=user.patient_profile)
        return qs  # Admin


class AppointmentStatusUpdateView(generics.UpdateAPIView):
    """
    PATCH /api/appointments/<pk>/status/
    Doctor/Admin can update status and notes.
    """
    serializer_class   = AppointmentStatusUpdateSerializer
    permission_classes = [IsAdminOrDoctor]
    queryset           = Appointment.objects.all()
    http_method_names  = ['patch']


class CancelAppointmentView(APIView):
    """
    PATCH /api/appointments/<pk>/cancel/
    Patient can cancel their own pending appointment.
    """
    permission_classes = [IsPatient]

    def patch(self, request, pk):
        try:
            appt = Appointment.objects.get(pk=pk, patient=request.user.patient_profile)
        except Appointment.DoesNotExist:
            return Response({'detail': 'Appointment not found.'}, status=status.HTTP_404_NOT_FOUND)

        if appt.status not in ['pending', 'confirmed']:
            return Response(
                {'detail': 'Only pending or confirmed appointments can be cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        appt.status = 'cancelled'
        appt.save()
        return Response({'detail': 'Appointment cancelled.'})


class DoctorAppointmentsByDateView(generics.ListAPIView):
    """
    GET /api/appointments/doctor/<pk>/by-date/?date=2025-01-01
    View a doctor's appointments on a specific date.
    """
    serializer_class   = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        date = self.request.query_params.get('date')
        qs   = Appointment.objects.filter(
            doctor__id=self.kwargs['pk'],
            status__in=['pending', 'confirmed']
        ).select_related('doctor__user', 'patient__user')
        if date:
            qs = qs.filter(date=date)
        return qs
