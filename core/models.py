from django.db import models

from django.db import models
from django.utils.crypto import get_random_string
from django.contrib.auth.models import User


## Dashboard functions ##
class Household(models.Model):
    """Represents a shared living space."""
    name = models.CharField(max_length=100)
    invite_code = models.CharField(max_length=20, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.invite_code:
            self.invite_code = get_random_string(length=8)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
    
class Announcement(models.Model):
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='announcements')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    link = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_pinned = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        return f"{self.title} - {self.household.name}" 
    
class SharedItem(models.Model):
    """Represents a communal item like soap or paper towels."""
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='shared_items')
    name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=[
        ('OK', 'OK'),
        ('LOW', 'Low'),
        ('NEEDED', 'Needed'),
        ('PURCHASED', 'Purchased')
    ], default='OK')
    purchased_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    purchased_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} at {self.household.name}"

class Note(models.Model):
    """For announcements, notes, and links."""
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='notes')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    assigned_to = models.ManyToManyField(User, related_name='assigned_notes', blank=True)
    is_sticky = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_sticky','-created_at']

    def __str__(self):
        return f"Note by {self.author.username} in {self.household.name}"

class Chore(models.Model):
    """Represents a recurring or one-off task."""
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='chores')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_rotating = models.BooleanField(default=False)
    rotation_order = models.JSONField(default=list, blank=True)
    current_rotation_index = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} at {self.household.name}"



## User Related ##
class UserProfile(models.Model):
    """Extends Django's built-in User model with household info."""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    household = models.ForeignKey(Household, on_delete=models.SET_NULL, null=True, blank=True, related_name='members')
    is_available = models.BooleanField(default=False)
    last_seen_home = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.user.username


## Channels related ##  
class Message(models.Model):
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.sender.username}: {self.content[:30]}"
    
## Scheduler related 

class Chore(models.Model):
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='chores')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_rotating = models.BooleanField(default=False)
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} at {self.household.name}"