from rest_framework import serializers
from apps.appointments.serializers import AppointmentSerializer
from .models import Prescription, Medication


class MedicationSerializer(serializers.ModelSerializer):
    frequency_display = serializers.CharField(source='get_frequency_display', read_only=True)

    class Meta:
        model  = Medication
        fields = ['id', 'name', 'dosage', 'frequency', 'frequency_display', 'duration', 'instructions']


class PrescriptionSerializer(serializers.ModelSerializer):
    appointment = AppointmentSerializer(read_only=True)
    medications = MedicationSerializer(many=True, read_only=True)

    class Meta:
        model  = Prescription
        fields = ['id', 'appointment', 'diagnosis', 'notes', 'follow_up', 'medications', 'created_at']


class MedicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Medication
        fields = ['name', 'dosage', 'frequency', 'duration', 'instructions']


class PrescriptionCreateSerializer(serializers.ModelSerializer):
    """Doctor creates prescription for a completed appointment."""
    medications = MedicationCreateSerializer(many=True)

    class Meta:
        model  = Prescription
        fields = ['appointment', 'diagnosis', 'notes', 'follow_up', 'medications']

    def validate_appointment(self, appointment):
        if appointment.status != 'completed':
            raise serializers.ValidationError('Prescription can only be written for completed appointments.')
        if hasattr(appointment, 'prescription'):
            raise serializers.ValidationError('A prescription already exists for this appointment.')
        return appointment

    def create(self, validated_data):
        medications_data = validated_data.pop('medications')
        prescription = Prescription.objects.create(**validated_data)
        for med_data in medications_data:
            Medication.objects.create(prescription=prescription, **med_data)
        return prescription

    def update(self, instance, validated_data):
        medications_data = validated_data.pop('medications', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if medications_data is not None:
            instance.medications.all().delete()
            for med_data in medications_data:
                Medication.objects.create(prescription=instance, **med_data)
        return instance
