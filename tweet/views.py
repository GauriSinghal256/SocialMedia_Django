from django.shortcuts import render
from .forms import TweetForm
from .forms import UserRegistrationForm
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from .models import Profile, Tweet
from .forms import ProfileForm
from django.db.models import Q

def search_users(request):
    query = request.GET.get('q', '')   # fetch ?q= from URL
    users = []

    if query:
        users = User.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
        )

    return render(request, 'search_users.html', {'users': users, 'query': query})


def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    tweets = Tweet.objects.filter(user=user).order_by('-created_at')
    return render(request, 'profile.html', {'profile_user': user, 'tweets': tweets})


@login_required
def profile_edit(request, username):
    user = get_object_or_404(User, username=username)
    
    # Only allow editing own profile
    if request.user != user:
        return redirect('profile', username=username)
    
    profile = user.profile
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile', username=username)
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'profile_edit.html', {'form': form, 'profile_user': user})

def index(request):
    return render(request, 'index.html')


def tweet_list(request):
    tweets = Tweet.objects.all().order_by('-created_at')
    return render(request , 'tweet_list.html', {'tweets': tweets})

@login_required  # ensures only logged-in users can access
def myTweets(request):
    # Get tweets of the current logged-in user only
    tweets = Tweet.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'tweet_list.html', {'tweets': tweets})

@login_required
def tweet_create(request):
    if request.method == 'POST':
        form = TweetForm(request.POST , request.FILES)
        if form.is_valid():
            tweet =  form.save(commit=False)
            tweet.user = request.user
            tweet.save()
            return redirect('tweet_list')
    else:
        form = TweetForm()
    return render(request, 'tweet_form.html', {'form': form})


@login_required
def tweet_edit(request , tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id , user = request.user)
    if request.method == 'POST':
        form = TweetForm(request.POST, request.FILES, instance=tweet)
        if form.is_valid():
            tweet = form.save(commit=False)
            tweet.user = request.user
            tweet.save()
            return redirect('tweet_list')
    else:
        form = TweetForm(instance=tweet)  # Pre-fill form with existing tweet data
    return render(request, 'tweet_form.html', {'form': form})


@login_required
def tweet_delete(request , tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id , user = request.user)
    if request.method == 'POST':
        tweet.delete()
        return redirect('tweet_list')
    return render(request, 'tweet_confirm_delete.html', {'tweet': tweet})


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()  # save user first

            # Create profile if not exists
            is_private = form.cleaned_data.get('is_private') == 'True'
            Profile.objects.get_or_create(user=user, defaults={'is_private': is_private})

            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})
