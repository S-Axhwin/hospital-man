from django.contrib import admin
from .models import Doctor, DoctorSchedule, Specialization


@admin.register(Specialization)
class SpecializationAdmin(admin.ModelAdmin):
    list_display  = ['name']
    search_fields = ['name']


class ScheduleInline(admin.TabularInline):
    model  = DoctorSchedule
    extra  = 0


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display   = ['user', 'specialization', 'license_number', 'consultation_fee', 'is_available']
    list_filter    = ['specialization', 'is_available']
    search_fields  = ['user__first_name', 'user__last_name', 'license_number']
    inlines        = [ScheduleInline]
