from django import forms
from .models import Story, StoryImage


# ✅ Custom widget to allow multiple file uploads
class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class StoryForm(forms.ModelForm):
    class Meta:
        model = Story
        fields = ['title', 'description', 'is_private']


class StoryImageForm(forms.ModelForm):
    image = forms.ImageField(
        label='Upload Images',
        required=False,
        widget=MultiFileInput(attrs={'multiple': True})
    )

    class Meta:
        model = StoryImage
        fields = ['image']
