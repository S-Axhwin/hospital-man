from rest_framework import serializers
from apps.accounts.serializers import UserSerializer
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    user    = UserSerializer(read_only=True)
    age     = serializers.IntegerField(read_only=True)

    class Meta:
        model  = Patient
        fields = [
            'id', 'user', 'age', 'date_of_birth', 'gender', 'blood_group',
            'address', 'emergency_contact_name', 'emergency_contact_phone',
            'allergies', 'medical_history', 'created_at',
        ]


class PatientCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Patient
        fields = [
            'user', 'date_of_birth', 'gender', 'blood_group',
            'address', 'emergency_contact_name', 'emergency_contact_phone',
            'allergies', 'medical_history',
        ]

    def validate_user(self, user):
        if user.role != 'patient':
            raise serializers.ValidationError('User must have the patient role.')
        return user


class PatientUpdateSerializer(serializers.ModelSerializer):
    """Patient updates their own profile — cannot change user."""
    class Meta:
        model  = Patient
        fields = [
            'date_of_birth', 'gender', 'blood_group',
            'address', 'emergency_contact_name', 'emergency_contact_phone',
            'allergies', 'medical_history',
        ]
