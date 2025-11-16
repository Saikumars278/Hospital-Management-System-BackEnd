from django.urls import path,include
from adminapp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.adminlogin), 
    path('appointmentList/',views.appointmentlist,name='appointmentList'), #APPOINTMENT LIST API PATH
    path('doctorManagement/',views.doctorManagement,name='doctorManagement'), #DOCTOR MANAGEMENT API PATH
    path('patient_list/', views.patientlist, name='patientlist'),
    path('toggle_user/<int:user_id>/', views.toggle_user_status, name='toggle_user'),
    path('add/',views.add_doctor),
    path('edit/<int:doctor_id>/', views.edit_doctor, name='edit_doctor'),
     path('delete/<int:doctor_id>/', views.delete_doctor, name='delete_doctor'),  # Delete doctor URL
    path('patienthistory/<int:user_id>/', views.patienthistory, name='patienthistory'),
    path('viewdoctor/<int:id>/',views.viewdoctors),
    path('report/',views.report),
    path('', views.admin_logout, name='admin_logout'),

    path('Siginup/',views.Signup),                  #siginup API PATH
    path('login/',views.login),                     #LOGIN API PATH
    path('doctors/', views.doctor_list),             #HOME PAGE API 
    path('DoctorView/<int:id>/',views. viewdoctor),  #VIEWDOCTOR API 
    path('book_appointment/',views.book_appointment), #BOOKAPPOINTMENT API
    path('profile_view/',views.profile_view),         #PROFILE VIEW API
    path('get_user_appointments/', views.get_user_appointments),
    path('appointments/<int:id>/', views.cancel_appointment),
]
    
urlpatterns += static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT)

