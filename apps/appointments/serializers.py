from rest_framework import serializers
from apps.doctors.serializers import DoctorSerializer
from apps.patients.serializers import PatientSerializer
from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    doctor  = DoctorSerializer(read_only=True)
    patient = PatientSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model  = Appointment
        fields = [
            'id', 'doctor', 'patient', 'date', 'start_time', 'end_time',
            'status', 'status_display', 'reason', 'notes', 'created_at',
        ]


class AppointmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Appointment
        fields = ['doctor', 'patient', 'date', 'start_time', 'end_time', 'reason']

    def validate(self, data):
        # Check slot availability
        overlapping = Appointment.objects.filter(
            doctor=data['doctor'],
            date=data['date'],
            status__in=['pending', 'confirmed'],
        )
        for appt in overlapping:
            if not (data['end_time'] <= appt.start_time or data['start_time'] >= appt.end_time):
                raise serializers.ValidationError(
                    'This time slot is already booked for the selected doctor.'
                )
        # Validate times
        if data['start_time'] >= data['end_time']:
            raise serializers.ValidationError('Start time must be before end time.')
        return data


class AppointmentStatusUpdateSerializer(serializers.ModelSerializer):
    """Used by doctors/admin to update status or add notes."""
    class Meta:
        model  = Appointment
        fields = ['status', 'notes']


class PatientAppointmentCreateSerializer(serializers.ModelSerializer):
    """Patient books their own appointment — patient field is auto-set."""
    class Meta:
        model  = Appointment
        fields = ['doctor', 'date', 'start_time', 'end_time', 'reason']

    def validate(self, data):
        overlapping = Appointment.objects.filter(
            doctor=data['doctor'],
            date=data['date'],
            status__in=['pending', 'confirmed'],
        )
        for appt in overlapping:
            if not (data['end_time'] <= appt.start_time or data['start_time'] >= appt.end_time):
                raise serializers.ValidationError('This time slot is already booked.')
        if data['start_time'] >= data['end_time']:
            raise serializers.ValidationError('Start time must be before end time.')
        return data
