import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login as auth_login, logout
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.status import HTTP_204_NO_CONTENT, HTTP_404_NOT_FOUND
from rest_framework.response import Response
from django.utils import timezone
from rest_framework.status import (
    HTTP_200_OK, HTTP_201_CREATED, HTTP_400_BAD_REQUEST, HTTP_403_FORBIDDEN, HTTP_404_NOT_FOUND
)
from rest_framework.authtoken.models import Token

from adminapp.models import Doctor, User
from .models import Appointment
from .serializers import AppointmentReadSerializer, AppointmentSerializer, DoctorSerializer, UserProfileSerializer

# ----------------- Admin Views -----------------

def adminlogin(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)
        if user and user.is_admin:
            auth_login(request, user)
            return redirect('appointmentList')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials or not an admin.'})

    return render(request, 'login.html')

def admin_logout(request):
    logout(request)
    return redirect('login')

def appointmentlist(request):
    doctors = Doctor.objects.all()
    selected_date = request.GET.get('date')
    selected_doctor = request.GET.get('doctor')

    appointments = Appointment.objects.all()
    if selected_date:
        appointments = appointments.filter(date=selected_date)
    if selected_doctor:
        appointments = appointments.filter(doctor__id=selected_doctor)

    return render(request, 'appointmentlist.html', {
        'appointments': appointments,
        'doctors': doctors,
        'selected_date': selected_date,
        'selected_doctor': selected_doctor
    })

def doctorManagement(request):
    doctors = Doctor.objects.all()
    return render(request, 'doctorManagement.html', {'doctors': doctors})

def add_doctor(request):
    if not request.user.is_authenticated:
        return redirect('/login/')

    if request.method == 'POST':
        name = request.POST.get('name')
        department = request.POST.get('department')
        qualification = request.POST.get('qualification')
        experience = request.POST.get('experience')
        image = request.FILES.get('image')

        if not name or not department:
            return render(request, 'add.html', {'error': 'Name and department are required.'})

        Doctor.objects.create(
            name=name,
            department=department,
            qualification=qualification,
            experience=experience,
            image=image
        )
        return redirect('/doctorManagement/')

    return render(request, 'add.html')

def edit_doctor(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)

    if request.method == 'POST':
        doctor.name = request.POST.get('name')
        doctor.department = request.POST.get('department')
        doctor.qualification = request.POST.get('qualification')
        doctor.experience = request.POST.get('experience')
        if 'image' in request.FILES:
            doctor.image = request.FILES['image']
        doctor.save()
        return redirect('doctorManagement')

    return render(request, 'edit.html', {'doctor': doctor})

def delete_doctor(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    if request.method == 'POST':
        doctor.delete()
    return redirect('doctorManagement')

def viewdoctors(request, id):
    doctor = get_object_or_404(Doctor, id=id)
    return render(request, 'viewdoctor.html', {'doctor': doctor})

def patientlist(request):
    patients = User.objects.filter(is_admin=False)
    return render(request, 'patient_list.html', {'patients': patients})

def toggle_user_status(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.is_active = not user.is_active
    user.save()
    return redirect('patientlist')

def patienthistory(request, user_id):
    patient = get_object_or_404(User, id=user_id)
    history = Appointment.objects.filter(user=patient).select_related('doctor')
    return render(request, 'Patienthistory.html', {'patient': patient, 'history': history})

def report(request):
    doctors = Doctor.objects.annotate(appointmentcount=Count('appointment'))
    data = [{
        'doctor_id': doc.id,
        'doctor_name': doc.name,
        'department': doc.department,
        'appointment_count': doc.appointmentcount
    } for doc in doctors]
    return render(request, 'report.html', {'data': data})

# ----------------- APIs -----------------

@api_view(['POST'])
@permission_classes([AllowAny])
def Signup(request):
    email = request.data.get("email")
    password = request.data.get("password")
    name = request.data.get("name")
    address = request.data.get("address")
    phonenumber = request.data.get("phonenumber")
    gender = request.data.get("gender")
    dob = request.data.get("dob")

    if not name or not email or not password:
        return Response({'message': 'All fields are required'}, status=HTTP_400_BAD_REQUEST)
    if User.objects.filter(email=email).exists():
        return JsonResponse({'message': 'Email already exists'}, status=HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(email=email, password=password)
    user.name = name
    user.address = address
    user.phonenumber = phonenumber
    user.gender = gender
    user.dateofbirth = dob
    user.save()

    return JsonResponse({'message': 'User created successfully'}, status=HTTP_200_OK)

@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    email = request.data.get("email")
    password = request.data.get("password")

    if not email or not password:
        return Response({'error': 'Please provide both email and password'}, status=HTTP_400_BAD_REQUEST)

    user = authenticate(request, username=email, password=password)

    if not user:
        return Response({'error': 'Incorrect email or password'}, status=HTTP_400_BAD_REQUEST)

    if not user.is_active:
        return Response({'error': 'Your account is inactive. Please contact support.'}, status=HTTP_403_FORBIDDEN)

    token, _ = Token.objects.get_or_create(user=user)
    return Response({'token': token.key}, status=HTTP_200_OK)

@api_view(['GET'])
@permission_classes([AllowAny])
def doctor_list(request):
    doctors = Doctor.objects.all()
    serializer = DoctorSerializer(doctors, many=True)
    return Response(serializer.data, status=HTTP_200_OK)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def book_appointment(request):
    serializer = AppointmentSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        appointment = serializer.save(user=request.user)

        # ✅ Increment doctor count
        doctor = appointment.doctor
        doctor.count = doctor.count + 1 if doctor.count else 1
        doctor.save()

        return Response({
            'message': 'Appointment booked successfully',
            'data': serializer.data
        }, status=HTTP_201_CREATED)

    return Response(serializer.errors, status=HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def viewdoctor(request, id):
    doctor = get_object_or_404(Doctor, id=id)
    serializer = DoctorSerializer(doctor)
    return Response(serializer.data)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    user = request.user

    if request.method == 'GET':
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)

    serializer = UserProfileSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'Profile updated successfully', 'data': serializer.data})
    return Response(serializer.errors, status=HTTP_400_BAD_REQUEST)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_appointments(request):
    today = timezone.now().date()
    appointments = Appointment.objects.filter(user=request.user)
    upcoming = appointments.filter(date__gte=today).order_by('date')
    past = appointments.filter(date__lt=today).order_by('-date')

    return Response({
        'upcoming': AppointmentReadSerializer(upcoming, many=True).data,
        'past': AppointmentReadSerializer(past, many=True).data
    })

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def cancel_appointment(request, id):
    try:
        appointment = Appointment.objects.get(id=id, user=request.user)
        appointment.delete()
        return Response({'message': 'Appointment cancelled'}, status=HTTP_204_NO_CONTENT)
    except Appointment.DoesNotExist:
        return Response({'error': 'Appointment not found'}, status=HTTP_404_NOT_FOUND)

