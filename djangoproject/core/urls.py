from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = 'core'

urlpatterns = [
    path('', views.index, name='index'),
    path('faculties/', views.faculty_list, name='faculties'),
    path('departments/', views.department_list, name='departments'),
    path('courses/', views.course_list, name='courses'),
    path('students/', views.student_list, name='students'),
    path('register/', views.registration_create, name='register'),
    path('registrations/', views.registration_list, name='registrations'),
    path('results/', views.results_view, name='results'),

    # Authentication routes (using Django auth views with custom templates)
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='core:login'), name='logout'),

    # Password reset (console backend will print email)
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='password_reset_form.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),

    # User registration (for new students)
    path('signup/', views.signup_view, name='signup'),
]
