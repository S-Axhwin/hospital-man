from django.contrib import admin
from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display  = ['patient', 'doctor', 'date', 'start_time', 'status', 'created_at']
    list_filter   = ['status', 'date']
    search_fields = ['patient__user__first_name', 'doctor__user__first_name']
    ordering      = ['-date', '-start_time']
