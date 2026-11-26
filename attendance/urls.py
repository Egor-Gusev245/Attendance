from django.urls import path
from attendance import views

urlpatterns = [
    path('', views.view_student, name='attendance_list'),
    path('save/', views.view_attendance, name='save_attendance'),
    path('register/', views.register_view, name='register'),
]