# core/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Household
from .models import Announcement

## User related

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


## Household related 
class HouseholdCreateForm(forms.ModelForm):
    class Meta:
        model = Household
        fields = ['name']

class HouseholdJoinForm(forms.Form):
    invite_code = forms.CharField(max_length=20, label="Invite Code")


## Dashboard related
class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'content', 'link']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full p-2 border rounded'}),
            'content': forms.Textarea(attrs={'class': 'w-full p-2 border rounded', 'rows': 3}),
            'link': forms.URLInput(attrs={'class': 'w-full p-2 border rounded', 'placeholder': 'Optional link'}),
        }