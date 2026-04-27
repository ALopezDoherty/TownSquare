# core/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.utils import timezone
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import CustomUserCreationForm, HouseholdCreateForm, HouseholdJoinForm, AnnouncementForm
from .models import Household, User, Note, Announcement, Chore
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.csrf import csrf_exempt
from .models import Message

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
        'now': timezone.now(),
    }
    return render(request, 'core/dashboard.html', context)


## Household related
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


## Announcement related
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
@csrf_exempt   # remove once CSRF tokens are properly sent via headers
def delete_announcement(request, announcement_id):
    announcement = get_object_or_404(Announcement, id=announcement_id)
    # Allow author or any household member to delete (adjust condition as needed)
    if request.user == announcement.author or request.user.userprofile.household == announcement.household:
        announcement.delete()
        return HttpResponse('')  # empty response, HTMX will remove the element
    return HttpResponse('Unauthorized', status=403)

@login_required
def edit_announcement(request, announcement_id):
    announcement = get_object_or_404(Announcement, id=announcement_id, author=request.user)
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, instance=announcement)
        if form.is_valid():
            form.save()
            # Return the updated static partial
            return render(request, 'core/announcement.html', {'announcement': announcement})
        else:
            return HttpResponse('Invalid form', status=400)
    else:
        # GET request: return the edit form HTML snippet
        return render(request, 'core/announcementEdit.html', {'announcement': announcement})


## Note related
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
        
        return render(request, 'core/StickyNote.html', {'note': note})
    
@login_required
def delete_note(request, note_id):
    note = get_object_or_404(Note, id=note_id)
    if request.user == note.author or request.user.userprofile.household == note.household:
        note.delete()
    return HttpResponse('')

## Channels related

@login_required
def chat_messages(request, household_id):
    """Return HTML of recent messages for the chat sidebar."""
    household = get_object_or_404(Household, id=household_id)
    # Ensure user is member
    if request.user.userprofile.household_id != household.id:
        return HttpResponse('Unauthorized', status=403)
    
    messages = household.messages.all()[:50]  # last 50 messages
    html = render_to_string('core/chatMessages.html', {'messages': messages})
    return HttpResponse(html)

@login_required
def scheduler(request):
    household = request.user.userprofile.household
    if not household:
        return redirect('dashboard')
    return render(request, 'core/scheduler.html', {'household': household})

@login_required
def chore_events(request, household_id):
    household = get_object_or_404(Household, id=household_id)
    chores = household.chores.all().select_related('assigned_to')
    events = []
    for chore in chores:
        if chore.due_date:
            events.append({
                'id': chore.id,
                'title': chore.title,
                'start': chore.due_date.isoformat(),
                'description': chore.description,
                'assigned_to': chore.assigned_to.username if chore.assigned_to else 'Unassigned',
                'color': '#4F46E5' if chore.assigned_to == request.user else '#9CA3AF'
            })
    return JsonResponse(events, safe=False)

@login_required
def create_chore(request):
    household = request.user.userprofile.household
    if request.method == 'POST' and household:
        title = request.POST.get('title')
        desc = request.POST.get('description', '')
        due = request.POST.get('due_date')
        assigned_id = request.POST.get('assigned_to')
        user = get_object_or_404(User, id=assigned_id) if assigned_id else None
        Chore.objects.create(
            household=household,
            title=title,
            description=desc,
            assigned_to=user,
            due_date=due or None
        )
        chores = household.chores.all().select_related('assigned_to')
        return render(request, 'core/_chore_list.html', {'chores': chores})
    return HttpResponse('Invalid request', status=400)

@login_required
def chore_list_html(request, household_id):
    household = get_object_or_404(Household, id=household_id)
    chores = household.chores.all().select_related('assigned_to')
    return render(request, 'core/choreList.html', {'chores': chores})


