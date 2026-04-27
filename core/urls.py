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
    path('note/<int:note_id>/delete/', views.delete_note, name='delete_note'),
    path('announcement/create/', views.create_announcement, name='create_announcement'),
    path('announcement/<int:announcement_id>/edit/', views.edit_announcement, name='edit_announcement'),
    path('announcement/<int:announcement_id>/delete/', views.delete_announcement, name='delete_announcement'),
    path('chat/<int:household_id>/messages/', views.chat_messages, name='chat_messages'),
    path('scheduler/', views.scheduler, name='scheduler'),
    path('scheduler/<int:household_id>/events/', views.chore_events, name='chore_events'),
    path('chore/create/', views.create_chore, name='create_chore'),
    path('scheduler/<int:household_id>/chores/', views.chore_list_html, name='chore_list_html'),
]