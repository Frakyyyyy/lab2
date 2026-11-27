from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(
        template_name='login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('attendance/add/', views.add_attendance, name='attendance_add'),
    path('profile/', views.profile, name='profile'),
    path('attendance/stats/', views.attendance_stats, name='attendance_stats'),
    path('attendance/group-stats/', views.group_stats, name='group_stats'),
    path('attendance/absentees/', views.absentees, name='absentees'),
    path('my-attendance/', views.my_attendance, name='my_attendance'),
    path('teacher/', views.teacher_panel, name='teacher_panel'),
]