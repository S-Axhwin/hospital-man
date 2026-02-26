from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin, IsAdminOrDoctor, IsDoctor
from .models import Doctor, DoctorSchedule, Specialization
from .serializers import (
    DoctorSerializer, DoctorCreateSerializer,
    DoctorScheduleSerializer, SpecializationSerializer
)


# ─── Specialization ───────────────────────────────────────────────────────────
class SpecializationListCreateView(generics.ListCreateAPIView):
    """GET all specializations (anyone) | POST create (admin only)."""
    queryset         = Specialization.objects.all()
    serializer_class = SpecializationSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdmin()]
        return [permissions.IsAuthenticated()]


class SpecializationDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset           = Specialization.objects.all()
    serializer_class   = SpecializationSerializer
    permission_classes = [IsAdmin]


# ─── Doctor CRUD ──────────────────────────────────────────────────────────────
class DoctorListView(generics.ListAPIView):
    """
    GET /api/doctors/
    Filterable by ?specialization=<id>&is_available=true
    """
    serializer_class   = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Doctor.objects.select_related('user', 'specialization').prefetch_related('schedules')
        spec    = self.request.query_params.get('specialization')
        avail   = self.request.query_params.get('is_available')
        if spec:
            qs = qs.filter(specialization__id=spec)
        if avail is not None:
            qs = qs.filter(is_available=avail.lower() == 'true')
        return qs


class DoctorCreateView(generics.CreateAPIView):
    """POST /api/doctors/  → admin only."""
    serializer_class   = DoctorCreateSerializer
    permission_classes = [IsAdmin]


class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/doctors/<pk>/  → anyone authenticated
    PUT    /api/doctors/<pk>/  → admin only
    DELETE /api/doctors/<pk>/  → admin only
    """
    queryset = Doctor.objects.select_related('user', 'specialization').prefetch_related('schedules')

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return DoctorCreateSerializer
        return DoctorSerializer

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsAdmin()]
        return [permissions.IsAuthenticated()]


class MyDoctorProfileView(generics.RetrieveUpdateAPIView):
    """
    GET/PUT /api/doctors/me/
    Doctor views and updates their own profile.
    """
    serializer_class   = DoctorSerializer
    permission_classes = [IsDoctor]

    def get_object(self):
        return self.request.user.doctor_profile

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return DoctorCreateSerializer
        return DoctorSerializer


# ─── Doctor Schedule ─────────────────────────────────────────────────────────
class DoctorScheduleView(generics.ListCreateAPIView):
    """
    GET  /api/doctors/<pk>/schedule/  → view schedule
    POST /api/doctors/<pk>/schedule/  → admin or the doctor themselves
    """
    serializer_class = DoctorScheduleSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminOrDoctor()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        return DoctorSchedule.objects.filter(doctor__id=self.kwargs['pk'])

    def perform_create(self, serializer):
        doctor = Doctor.objects.get(pk=self.kwargs['pk'])
        serializer.save(doctor=doctor)


class DoctorScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class   = DoctorScheduleSerializer
    permission_classes = [IsAdminOrDoctor]
    queryset           = DoctorSchedule.objects.all()
