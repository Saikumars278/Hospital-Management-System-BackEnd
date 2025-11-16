from rest_framework import serializers
from .models import Appointment, Doctor, User

class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = '__all__'


class  UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model =User
        fields = '__all__'


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['id', 'date', 'doctor', 'user']
        read_only_fields = ['user']

    def validate(self, data):
        user = self.context['request'].user
        doctor = data['doctor']
        date = data['date']

        if Appointment.objects.filter(user=user, doctor=doctor, date=date).exists():
            raise serializers.ValidationError("You have already booked an appointment with this doctor at this time.")
        
        return data
    
    class AppointmentWriteSerializer(serializers.ModelSerializer):
     class Meta:
        model = Appointment
        fields = ['id', 'date', 'doctor']
        read_only_fields = ['id']

    def validate(self, data):
        user = self.context['request'].user
        doctor = data['doctor']
        date = data['date']

        if Appointment.objects.filter(user=user, doctor=doctor, date=date).exists():
            raise serializers.ValidationError(
                "You have already booked an appointment with this doctor at this time."
            )
        return data


# Appointment serializer for read operations (nested doctor details)
class AppointmentReadSerializer(serializers.ModelSerializer):
    doctor = DoctorSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = ['id', 'doctor', 'date']


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = ['id', 'name', 'department', 'experience', 'count', 'image']

class AppointmentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['id', 'doctor', 'date']
        read_only_fields = ['id']

    def validate(self, data):
        user = self.context['request'].user
        doctor = data['doctor']
        date = data['date']
        if Appointment.objects.filter(user=user, doctor=doctor, date=date).exists():
            raise serializers.ValidationError("You have already booked an appointment with this doctor at this time.")
        return data

class AppointmentReadSerializer(serializers.ModelSerializer):
    doctor = DoctorSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = ['id', 'doctor', 'date']
        