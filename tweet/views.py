from django.shortcuts import render
from .forms import TweetForm
from .forms import UserRegistrationForm
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from .models import Profile, Tweet, Like, Comment
from .forms import ProfileForm
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST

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
    
    # Calculate stats
    total_likes = sum(tweet.get_like_count() for tweet in tweets)
    total_comments = sum(tweet.get_comment_count() for tweet in tweets)
    
    # Annotate each tweet with like/comment info
    for tweet in tweets:
        tweet.is_liked = tweet.is_liked_by_user(request.user) if request.user.is_authenticated else False
        tweet.like_count = tweet.get_like_count()
        tweet.comment_count = tweet.get_comment_count()
    
    return render(request, 'profile.html', {
        'profile_user': user, 
        'tweets': tweets,
        'total_likes': total_likes,
        'total_comments': total_comments,
    })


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
    # Annotate each tweet with like/comment info for the current user
    for tweet in tweets:
        tweet.is_liked = tweet.is_liked_by_user(request.user) if request.user.is_authenticated else False
        tweet.like_count = tweet.get_like_count()
        tweet.comment_count = tweet.get_comment_count()
    
    # Get recent stories (last 24 hours)
    from stories.models import Story
    from datetime import timedelta
    from django.utils import timezone
    
    if request.user.is_authenticated:
        from django.db.models import Q
        yesterday = timezone.now() - timedelta(days=1)
        stories = Story.objects.filter(
            (Q(is_private=False) | Q(user=request.user)),
            created_at__gte=yesterday
        ).order_by('-created_at').distinct()[:20]
        
        # Group stories by user
        stories_by_user = {}
        for story in stories:
            user_id = story.user.id
            if user_id not in stories_by_user:
                stories_by_user[user_id] = {
                    'user': story.user,
                    'stories': [],
                    'latest_story': story
                }
            stories_by_user[user_id]['stories'].append(story)
        
        stories_list = list(stories_by_user.values())
    else:
        stories_list = []
    
    return render(request, 'tweet_list.html', {
        'tweets': tweets,
        'stories_list': stories_list
    })

@login_required  # ensures only logged-in users can access
def myTweets(request):
    # Get tweets of the current logged-in user only
    tweets = Tweet.objects.filter(user=request.user).order_by('-created_at')
    # Annotate each tweet with like/comment info
    for tweet in tweets:
        tweet.is_liked = tweet.is_liked_by_user(request.user)
        tweet.like_count = tweet.get_like_count()
        tweet.comment_count = tweet.get_comment_count()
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


@login_required
@require_POST
def like_tweet(request, tweet_id):
    """Toggle like on a tweet (like if not liked, unlike if already liked)"""
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    like, created = Like.objects.get_or_create(user=request.user, tweet=tweet)
    
    if not created:
        # If like already exists, remove it (unlike)
        like.delete()
        is_liked = False
    else:
        is_liked = True
    
    like_count = tweet.get_like_count()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # AJAX request - return JSON
        return JsonResponse({
            'success': True,
            'is_liked': is_liked,
            'like_count': like_count
        })
    else:
        # Regular request - redirect back
        return redirect('tweet_list')


@login_required
@require_POST
def add_comment(request, tweet_id):
    """Add a comment to a tweet"""
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    comment_text = request.POST.get('comment_text', '').strip()
    
    if not comment_text:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'error': 'Comment cannot be empty'})
        return redirect('tweet_list')
    
    comment = Comment.objects.create(
        user=request.user,
        tweet=tweet,
        text=comment_text
    )
    
    comment_count = tweet.get_comment_count()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # AJAX request - return JSON
        return JsonResponse({
            'success': True,
            'comment_count': comment_count,
            'comment': {
                'id': comment.id,
                'text': comment.text,
                'username': comment.user.username,
                'created_at': comment.created_at.strftime('%b %d, %Y %H:%M')
            }
        })
    else:
        # Regular request - redirect back
        return redirect('tweet_list')


@login_required
def get_comments(request, tweet_id):
    """Get all comments for a tweet (for AJAX)"""
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    comments = Comment.objects.filter(tweet=tweet).order_by('-created_at')[:10]  # Get latest 10
    
    comments_data = [{
        'id': comment.id,
        'text': comment.text,
        'username': comment.user.username,
        'created_at': comment.created_at.strftime('%b %d, %Y %H:%M')
    } for comment in comments]
    
    return JsonResponse({
        'success': True,
        'comments': comments_data
    })
