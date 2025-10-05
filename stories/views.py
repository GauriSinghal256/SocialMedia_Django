from django.shortcuts import render, redirect
from .forms import StoryForm, StoryImageForm
from .models import Story, StoryImage
from django.contrib.auth.decorators import login_required
from django.db.models import Q


@login_required
def story_list(request):
    # Show all public stories + user's own private stories
    stories = Story.objects.filter(Q(is_private=False) | Q(user=request.user)).distinct()
    return render(request, 'stories/story_list.html', {'stories': stories})

@login_required
def story_create(request):
    if request.method == 'POST':
        form = StoryForm(request.POST, request.FILES)
        files = request.FILES.getlist('image')  # ✅ must match input name in form
        if form.is_valid():
            story = form.save(commit=False)
            story.user = request.user
            story.save()

            # ✅ Save multiple uploaded images
            for f in files:
                StoryImage.objects.create(story=story, image=f)

            return redirect('story_list')
    else:
        form = StoryForm()

    return render(request, 'stories/story_create.html', {'form': form})

