from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.core.cache import cache
from django.db.models import Count, Sum, Avg
from django.utils import timezone
from datetime import timedelta

from apps.accounts.models import User
from apps.appointments.models import Appointment
from apps.billing.models import Invoice
from apps.doctors.models import Doctor
from apps.patients.models import Patient
from apps.accounts.permissions import IsAdmin, IsDoctor, IsPatient


class AdminDashboardView(APIView):
    """
    GET /api/dashboard/admin/
    Cached for 5 minutes.
    """
    permission_classes = [IsAdmin]

    def get(self, request):
        cache_key = 'admin_dashboard_stats'
        data      = cache.get(cache_key)

        if not data:
            today = timezone.now().date()
            month_start = today.replace(day=1)

            # Counts
            total_doctors   = Doctor.objects.count()
            total_patients  = Patient.objects.count()
            total_appointments = Appointment.objects.count()

            # Appointments today
            today_appointments = Appointment.objects.filter(date=today).count()

            # Appointments this month by status
            this_month = Appointment.objects.filter(date__gte=month_start)
            appointments_by_status = dict(
                this_month.values_list('status')
                          .annotate(count=Count('id'))
                          .values_list('status', 'count')
            )

            # Revenue
            revenue_total = Invoice.objects.filter(
                payment_status='paid'
            ).aggregate(total=Sum('amount_paid'))['total'] or 0

            revenue_this_month = Invoice.objects.filter(
                payment_status='paid',
                paid_at__date__gte=month_start,
            ).aggregate(total=Sum('amount_paid'))['total'] or 0

            # Unpaid invoices
            pending_payments = Invoice.objects.filter(
                payment_status__in=['unpaid', 'partial']
            ).aggregate(total=Sum('total_amount'))['total'] or 0

            # Most active doctors
            top_doctors = list(
                Doctor.objects.annotate(total_appts=Count('appointments'))
                              .order_by('-total_appts')
                              .values('id', 'user__first_name', 'user__last_name', 'total_appts')[:5]
            )

            # Recent appointments
            recent_appointments = list(
                Appointment.objects.select_related('doctor__user', 'patient__user')
                                   .order_by('-created_at')[:5]
                                   .values(
                                       'id', 'date', 'start_time', 'status',
                                       'doctor__user__first_name', 'doctor__user__last_name',
                                       'patient__user__first_name', 'patient__user__last_name',
                                   )
            )

            data = {
                'overview': {
                    'total_doctors':       total_doctors,
                    'total_patients':      total_patients,
                    'total_appointments':  total_appointments,
                    'today_appointments':  today_appointments,
                },
                'appointments_by_status': appointments_by_status,
                'revenue': {
                    'total':        float(revenue_total),
                    'this_month':   float(revenue_this_month),
                    'pending':      float(pending_payments),
                },
                'top_doctors':         top_doctors,
                'recent_appointments': recent_appointments,
            }

            cache.set(cache_key, data, timeout=300)  # cache 5 min

        return Response(data)


class DoctorDashboardView(APIView):
    """
    GET /api/dashboard/doctor/
    Doctor sees their own stats — cached per doctor.
    """
    permission_classes = [IsDoctor]

    def get(self, request):
        doctor    = request.user.doctor_profile
        cache_key = f'doctor_dashboard_{doctor.id}'
        data      = cache.get(cache_key)

        if not data:
            today       = timezone.now().date()
            month_start = today.replace(day=1)

            my_appts = Appointment.objects.filter(doctor=doctor)

            today_appointments = list(
                my_appts.filter(date=today)
                        .select_related('patient__user')
                        .values(
                            'id', 'start_time', 'status', 'reason',
                            'patient__user__first_name', 'patient__user__last_name',
                        )
            )

            upcoming = list(
                my_appts.filter(date__gt=today, status__in=['pending', 'confirmed'])
                        .select_related('patient__user')
                        .order_by('date', 'start_time')
                        .values(
                            'id', 'date', 'start_time', 'status',
                            'patient__user__first_name', 'patient__user__last_name',
                        )[:10]
            )

            status_summary = dict(
                my_appts.values_list('status').annotate(count=Count('id')).values_list('status', 'count')
            )

            total_patients = my_appts.values('patient').distinct().count()

            data = {
                'doctor_id':         doctor.id,
                'name':              f"Dr. {request.user.get_full_name()}",
                'specialization':    str(doctor.specialization),
                'total_patients':    total_patients,
                'status_summary':    status_summary,
                'today_appointments': today_appointments,
                'upcoming_appointments': upcoming,
            }

            cache.set(cache_key, data, timeout=120)  # cache 2 min

        return Response(data)


class PatientDashboardView(APIView):
    """
    GET /api/dashboard/patient/
    Patient sees their own appointments and invoices.
    """
    permission_classes = [IsPatient]

    def get(self, request):
        patient   = request.user.patient_profile
        cache_key = f'patient_dashboard_{patient.id}'
        data      = cache.get(cache_key)

        if not data:
            today = timezone.now().date()

            my_appts = Appointment.objects.filter(patient=patient)

            upcoming = list(
                my_appts.filter(date__gte=today, status__in=['pending', 'confirmed'])
                        .select_related('doctor__user', 'doctor__specialization')
                        .order_by('date', 'start_time')
                        .values(
                            'id', 'date', 'start_time', 'status', 'reason',
                            'doctor__user__first_name', 'doctor__user__last_name',
                            'doctor__specialization__name',
                        )[:5]
            )

            past = list(
                my_appts.filter(status='completed')
                        .select_related('doctor__user')
                        .order_by('-date')
                        .values(
                            'id', 'date', 'status',
                            'doctor__user__first_name', 'doctor__user__last_name',
                        )[:5]
            )

            unpaid_invoices = list(
                Invoice.objects.filter(
                    appointment__patient=patient,
                    payment_status__in=['unpaid', 'partial'],
                ).values('id', 'invoice_number', 'total_amount', 'amount_paid', 'payment_status')
            )

            data = {
                'patient_id':       patient.id,
                'name':             request.user.get_full_name(),
                'upcoming_appointments': upcoming,
                'past_appointments': past,
                'unpaid_invoices':   unpaid_invoices,
                'total_appointments': my_appts.count(),
            }

            cache.set(cache_key, data, timeout=60)  # cache 1 min

        return Response(data)
