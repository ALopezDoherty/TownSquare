# core/urls.py
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('household/create/', views.create_household, name='createHousehold'),
    path('household/join/', views.join_household, name='joinHousehold'),
    path('note/create/', views.create_note, name='create_note'),
    path('announcement/create/', views.create_announcement, name='create_announcement'),
]