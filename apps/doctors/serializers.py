from rest_framework import serializers
from apps.accounts.serializers import UserSerializer
from .models import Doctor, DoctorSchedule, Specialization


class SpecializationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Specialization
        fields = '__all__'


class DoctorScheduleSerializer(serializers.ModelSerializer):
    day_name = serializers.CharField(source='get_day_display', read_only=True)

    class Meta:
        model  = DoctorSchedule
        fields = ['id', 'day', 'day_name', 'start_time', 'end_time', 'is_active']


class DoctorSerializer(serializers.ModelSerializer):
    user           = UserSerializer(read_only=True)
    specialization = SpecializationSerializer(read_only=True)
    schedules      = DoctorScheduleSerializer(many=True, read_only=True)
    full_name      = serializers.SerializerMethodField()

    class Meta:
        model  = Doctor
        fields = [
            'id', 'user', 'full_name', 'specialization',
            'license_number', 'bio', 'years_experience',
            'consultation_fee', 'is_available', 'schedules',
            'created_at',
        ]

    def get_full_name(self, obj):
        return f"Dr. {obj.user.get_full_name()}"


class DoctorCreateSerializer(serializers.ModelSerializer):
    """Used by admin when creating/updating doctor profiles."""
    class Meta:
        model  = Doctor
        fields = [
            'user', 'specialization', 'license_number',
            'bio', 'years_experience', 'consultation_fee', 'is_available',
        ]

    def validate_user(self, user):
        if user.role != 'doctor':
            raise serializers.ValidationError('User must have the doctor role.')
        return user
