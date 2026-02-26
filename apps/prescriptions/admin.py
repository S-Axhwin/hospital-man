from django.contrib import admin
from .models import Prescription, Medication


class MedicationInline(admin.TabularInline):
    model = Medication
    extra = 0


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['appointment', 'diagnosis', 'follow_up', 'created_at']
    inlines      = [MedicationInline]
