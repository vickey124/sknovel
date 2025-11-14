from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Novel, Comment
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError
from .models import Competition,CompetitionRegistration, CompetitionStory,CompetitionResult
from datetime import datetime
from django.utils import timezone
from django.http import JsonResponse



 

def home(request):
    novels = Novel.objects.all().order_by('-uploaded_at')
    members = User.objects.all()  # எல்லா register ஆன users
    query = request.GET.get("q")
    if query:
        novels = novels.filter(title__icontains=query)
    return render(request, 'home.html', {
        "novels": novels,
        "members": members
    })



def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        # Input validation
        if not username or not password:
            return render(request, 'login.html', {'error': 'Username and password are required'})
        
        # Check for account lockout
        from django.core.cache import cache
        lockout_key = f"account_lockout_{username}"
        if cache.get(lockout_key):
            return render(request, 'login.html', {'error': 'Account temporarily locked. Please try again later.'})
        
        user = authenticate(request, username=username, password=password)
        if user and user.is_active:
            # Clear failed attempts on successful login
            cache.delete(f"login_attempts_user_{username}")
            
            login(request, user)
            
            # Set security session markers
            request.session['security_ip'] = request.META.get('REMOTE_ADDR')
            request.session['security_ua'] = request.META.get('HTTP_USER_AGENT', '')
            request.session['login_time'] = timezone.now().isoformat()
            
            next_url = request.GET.get('next') or request.POST.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('home')
        else:
            # Record failed attempt
            attempts_key = f"login_attempts_user_{username}"
            attempts = cache.get(attempts_key, 0) + 1
            cache.set(attempts_key, attempts, 1800)  # 30 minutes
            
            # Lock account after 5 failed attempts
            if attempts >= 5:
                cache.set(lockout_key, True, 1800)  # 30 minutes lockout
                return render(request, 'login.html', {'error': 'Account locked due to multiple failed attempts'})
            
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    
    next_url = request.GET.get('next')
    return render(request, 'login.html', {'next': next_url})

def user_signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already taken'})

        try:
            User.objects.create_user(username=username, password=password)
            return redirect('login')
        except IntegrityError:
            return render(request, 'signup.html', {'error': 'An error occurred. Please try again.'})

    return render(request, 'signup.html')

def logout_views(request):
    logout(request)
    return redirect('home')





def forgot_password_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        if User.objects.filter(username=username).exists():
            return redirect('reset_password', username=username)
        else:
            messages.error(request, 'Username not found.')
    return render(request, 'forgot_password.html')


def reset_password_view(request, username):
    user = get_object_or_404(User, username=username)

    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
        elif len(new_password) < 4:
            messages.warning(request, "Password must be at least 4 characters.")
        else:
            user.password = make_password(new_password)
            user.save()
            messages.success(request, "Password reset successfully. You can now login.")
            return redirect('login')

    return render(request, 'reset_password.html', {'username': username})






def vithimurai_view(request):
    return render(request, 'vithimurai.html')

def introduction_view(request):
    return render(request, 'introduction.html')







def competition_results_view(request):
    result = None
    error_message = None
    
    if request.method == 'POST':
        registration_number = request.POST.get('registration_number')
        if registration_number:
            try:
                from .models import CompetitionResult
                registration = CompetitionRegistration.objects.get(registration_number=registration_number)
                result = CompetitionResult.objects.get(registration=registration)
            except CompetitionRegistration.DoesNotExist:
                error_message = "Invalid registration number. Please check and try again."
            except CompetitionResult.DoesNotExist:
                error_message = "Results not yet announced for this registration number."
        else:
            error_message = "Please enter a registration number."
    
    return render(request, 'competition_results.html', {
        'result': result,
        'error_message': error_message
    })




@login_required
def post_story(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        previous_part_id = request.POST.get('previous_part')

        if title and content:
            novel = Novel.objects.create(
                title=title,
                content=content,
                uploaded_by=request.user
            )

            # If it's a continuation, link to previous part
            if previous_part_id:
                try:
                    previous_part = Novel.objects.get(id=previous_part_id)
                    previous_part.next_part = novel  # assuming you have a next_part field
                    previous_part.save()
                except Novel.DoesNotExist:
                    pass  # Ignore linking if previous part not found

            messages.success(request, "Your story was posted successfully!")

            # Redirect to same page with a flag
            return redirect(f"{request.path}?next_part_suggested=1&title={title}")

        else:
            messages.error(request, "Title and content are essential!")

    user_novels = Novel.objects.filter(uploaded_by=request.user)
    return render(request, 'post.html', {
        'user_novels': user_novels
    })



def home_view(request):
    query = request.GET.get('q')
    if query:
        novels = Novel.objects.filter(title__icontains=query)
        is_search = True
    else:
        novels = Novel.objects.all()
        is_search=False
    return render(request, 'home.html', {'novels': novels})


    

@csrf_exempt
def like_novel(request, pk):
    novel = get_object_or_404(Novel, pk=pk)
    liked_novels = request.session.get('liked_novels', [])
    
    if pk in liked_novels:
        # Unlike - remove like
        novel.likes -= 1
        novel.save()
        liked_novels.remove(pk)
        liked = False
    else:
        # Like - add like
        novel.likes += 1
        novel.save()
        liked_novels.append(pk)
        liked = True
    
    request.session['liked_novels'] = liked_novels
    
    if request.headers.get('Content-Type') == 'application/json':
        return JsonResponse({'likes': novel.likes, 'liked': liked})
    return redirect('novel_detail', pk=pk)    





def novel_detail(request, pk):
    novel = get_object_or_404(Novel, pk=pk)
    
    # Check if user has liked this novel
    liked_novels = request.session.get('liked_novels', [])
    is_liked = pk in liked_novels

    comments = novel.comments.all().order_by('-created_at')
    return render(request, 'novel_detail.html', {
        'novel': novel,
        'comments': comments,
        'is_liked': is_liked,
    })





def competition_view(request):
    """
    Display all active competitions, handle registration,
    and provide context for 'competition results' button logic.
    """
    # Show active competitions
    competitions = Competition.objects.filter(
        is_active=True,
        end_date__gte=timezone.now()
    ).order_by('-start_date')

    # If user already registered but waiting for ID, force redirect
    if request.session.get("waiting_for_id", False):
        return redirect('competition_upload')

    if request.method == "POST":
        competition_id = request.POST.get('competition_id')
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')

        if not (competition_id and name and email and phone):
            messages.error(request, "Please fill all required fields.")
            return redirect('competition')

        # Validate email using utility functions
        from .email_utils import is_email_format_valid, validate_email_domain

        if not is_email_format_valid(email):
            messages.error(request, "Please enter a valid email address.")
            return redirect('competition')

        if not validate_email_domain(email):
            messages.error(request, "Please use a real email address.")
            return redirect('competition')

        competition = get_object_or_404(Competition, id=competition_id)

        # Create registration WITHOUT registration_number (admin will assign later)
        CompetitionRegistration.objects.create(
            competition=competition,
            name=name,
            email=email,
            phone=phone,
            registration_number=None
        )
        request.session["waiting_for_id"] = True  

        messages.success(request, "Registration submitted. Admin will provide your Registration ID soon.")
        return redirect('competition_upload')

    # Pass current time to template for results button logic
    context = {
        'competitions': competitions,
        'now': timezone.now()  # <-- current datetime for template checks
    }

    return render(request, 'competition.html', context)



def competition_upload_view(request):
    """
    Page where user enters registration_number and uploads competition story.
    """
    competitions_active = Competition.objects.filter(is_active=True, end_date__gte=timezone.now()).order_by('-start_date')

    if request.method == "POST":
        reg_no = request.POST.get('registration_number')
        title = request.POST.get('title')
        content = request.POST.get('content')

        if not (reg_no and title and content):
            messages.error(request, "Please fill all fields (Registration ID, title, content).")
            return redirect('competition_upload')

        try:
            registration = CompetitionRegistration.objects.get(registration_number=reg_no)
        except CompetitionRegistration.DoesNotExist:
            messages.error(request, "Invalid Registration Number. Please check your email for the correct registration number.")
            return redirect('competition_upload')

        # Check competition still active
        comp = registration.competition
        if not (comp.is_active and comp.end_date >= timezone.now()):
            messages.error(request, "Cannot upload: the competition is not active or already ended.")
            return redirect('competition_upload')

        # Check if already uploaded
        try:
            existing_story = CompetitionStory.objects.get(registration=registration)
            messages.error(request, "You have already uploaded a story for this registration.")
            return redirect('competition_upload')
        except CompetitionStory.DoesNotExist:
            pass  # Good, no existing story

        # Create CompetitionStory
        CompetitionStory.objects.create(
            registration=registration,
            title=title,
            content=content
        )

        request.session.pop("waiting_for_id", None)

        messages.success(request, "Your story has been uploaded successfully. Good luck!")
        return redirect('competition_results')

    return render(request, 'competition_upload.html', {'competitions_active': competitions_active})



from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from django.urls import reverse
from .models import Novel, Comment

def post_comment(request, novel_id):
    novel = get_object_or_404(Novel, id=novel_id)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            # Redirect to login page with ?next=current page
            login_url = reverse('login')  # Make sure your login URL name is 'login'
            next_url = request.get_full_path()
            return JsonResponse({
                'success': False,
                'error': 'Login required',
                'redirect_url': f'{login_url}?next={next_url}'
            })

        message = request.POST.get('message')
        if message:
            comment = Comment.objects.create(
                novel=novel,
                name=request.user.username,
                message=message
            )
            return JsonResponse({
                'success': True,
                'name': comment.name,
                'message': comment.message,
                'created_at': comment.created_at.strftime('%d %b %Y, %H:%M')
            })

    return redirect('novel_detail', pk=novel.id)



def competition_stories_view(request):
    from .models import CompetitionStory
    stories = CompetitionStory.objects.all().order_by('-uploaded_at')
    return render(request, 'competition_stories.html', {'stories': stories})


def competition_story_detail(request, pk):
    from .models import CompetitionStory
    story = get_object_or_404(CompetitionStory, pk=pk)
    return render(request, 'competition_story_detail.html', {'story': story})


def whats_new_view(request):
    from .models import AdminUpdate
    admin_updates = AdminUpdate.objects.filter(is_active=True).order_by('-created_at')
    
    return render(request, 'whats_new.html', {
        'admin_updates': admin_updates
    })


def all_members_view(request):

    # Authors → atleast one novel uploaded users
    authors = User.objects.filter(novel__isnull=False).distinct()

    # Normal members → not uploaded any stories
    normal_members = User.objects.exclude(id__in=authors)

    # All members
    all_members = User.objects.all().order_by("username")

    # Add stories for each author
    authors_with_stories = []
    for author in authors:
        stories = Novel.objects.filter(uploaded_by=author)
        authors_with_stories.append({
            "author": author,
            "stories": stories
        })

    return render(request, "members.html", {
        "authors_with_stories": authors_with_stories,
        "normal_members": normal_members,
        "all_members": all_members,
    })
