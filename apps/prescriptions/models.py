from django.db import models
from apps.appointments.models import Appointment


class Prescription(models.Model):
    appointment = models.OneToOneField(
        Appointment, on_delete=models.CASCADE, related_name='prescription'
    )
    diagnosis   = models.TextField()
    notes       = models.TextField(blank=True)
    follow_up   = models.DateField(null=True, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Prescription for {self.appointment.patient} — {self.appointment.date}"

    class Meta:
        db_table = 'prescriptions'
        ordering = ['-created_at']


class Medication(models.Model):
    """Individual medicines within a prescription."""
    FREQUENCY_CHOICES = [
        ('once_daily',    'Once Daily'),
        ('twice_daily',   'Twice Daily'),
        ('thrice_daily',  'Three Times Daily'),
        ('every_8_hours', 'Every 8 Hours'),
        ('as_needed',     'As Needed'),
    ]

    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name='medications')
    name         = models.CharField(max_length=200)
    dosage       = models.CharField(max_length=100, help_text='e.g., 500mg')
    frequency    = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    duration     = models.CharField(max_length=100, help_text='e.g., 7 days')
    instructions = models.TextField(blank=True, help_text='e.g., Take after meals')

    def __str__(self):
        return f"{self.name} ({self.dosage}) — {self.get_frequency_display()}"

    class Meta:
        db_table = 'medications'
