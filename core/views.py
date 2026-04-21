# core/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, HouseholdCreateForm, HouseholdJoinForm, AnnouncementForm
from .models import Household, UserProfile, Note, Announcement

def register(request):
    """Handle user registration and automatically create a UserProfile."""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log them in immediately after signup
            messages.success(request, f'Welcome, {user.username}!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/register.html', {'form': form})

@login_required
def dashboard(request):
    """Main landing page after login. Shows household info or prompts to join/create."""
    user_profile = request.user.userprofile
    household = user_profile.household

    context = {
        'household': household,
        'has_household': household is not None,
    }
    return render(request, 'core/dashboard.html', context)

@login_required
def create_household(request):
    """Create a new household and assign the current user as first member."""
    if request.method == 'POST':
        form = HouseholdCreateForm(request.POST)
        if form.is_valid():
            household = form.save()
            # Link current user to this household
            user_profile = request.user.userprofile
            user_profile.household = household
            user_profile.save()
            messages.success(request, f'Household "{household.name}" created! Invite code: {household.invite_code}')
            return redirect('dashboard')
    else:
        form = HouseholdCreateForm()
    return render(request, 'core/createHousehold.html', {'form': form})

@login_required
def join_household(request):
    """Join an existing household using an invite code."""
    if request.method == 'POST':
        form = HouseholdJoinForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['invite_code']
            try:
                household = Household.objects.get(invite_code=code)
                user_profile = request.user.userprofile
                user_profile.household = household
                user_profile.save()
                messages.success(request, f'You have joined {household.name}!')
                return redirect('dashboard')
            except Household.DoesNotExist:
                messages.error(request, 'Invalid invite code. Please try again.')
    else:
        form = HouseholdJoinForm()
    return render(request, 'core/joinHousehold.html', {'form': form})

@login_required
def create_announcement(request):
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.household = request.user.userprofile.household
            announcement.author = request.user
            announcement.save()
            return render(request, 'core/announcement.html', {'announcement': announcement})
    return HttpResponse('', status=400)

@login_required
def create_note(request):
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if not content:
            return HttpResponse('', status=400)
        
        household = request.user.userprofile.household
        note = Note.objects.create(
            household=household,
            author=request.user,
            content=content,
            is_sticky=request.POST.get('is_sticky') == 'true',
            expires_at=request.POST.get('expires_at') or None,
        )
        
        assigned_ids = request.POST.getlist('assigned_to')
        if assigned_ids:
            note.assigned_to.set(assigned_ids)
        
        # Return appropriate partial based on stickiness
        template = 'core/stickyNote.html' if note.is_sticky else 'core/note.html'
        return render(request, template, {'note': note})
