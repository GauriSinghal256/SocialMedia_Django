from django import forms
from .models import Tweet
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile
from django import forms
from .models import Profile

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField()
    ACCOUNT_TYPE_CHOICES = [
        (False, 'Public'),   # False = public
        (True, 'Private')    # True = private
    ]
    is_private = forms.ChoiceField(
        choices=ACCOUNT_TYPE_CHOICES, 
        widget=forms.RadioSelect,
        label="Account Type"
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'is_private')


class TweetForm(forms.ModelForm):
    class Meta:
        model = Tweet
        fields = ['text','photo']

        



class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'avatar', 'location', 'website']