from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .forms import LoginForm
from .models import CustomUser



def user_login(request):
    """Handle user login with email"""
    if request.user.is_authenticated:
        return redirect_to_proper_dashboard(request.user)
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.get_full_name()}!")
                return redirect_to_proper_dashboard(user)
            else:
                messages.warning(request, "Invalid email or password.")
        else:
            messages.warning(request, "Please correct the errors below.")
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {
        'form': form,
        'title': 'Login'
    })


def redirect_to_proper_dashboard(user):
    """Helper function to redirect users based on their role"""
    if user.role == 'student':
        # if not user.student_id:  # Profile not completed
        #     return redirect('accounts:complete_profile')
        return redirect('payments:payment_page')
    elif user.role in ['hod', 'treasurer', 'admin']:
        return redirect('payments:dashboard')
    return redirect('home')


def user_logout(request):
    """Handle user logout"""
    if request.user.is_authenticated:
        logout(request)
        messages.warning(request, "You have been logged out successfully.")
    return redirect('accounts:login')















# def register(request):
#     """Handle new user registration"""
#     if request.user.is_authenticated:
#         return redirect('home')
    
#     if request.method == 'POST':
#         form = RegistrationForm(request.POST)
#         if form.is_valid():
#             user = form.save(commit=False)
#             user.email = form.cleaned_data['email']
#             user.save()
            
#             # Log the user in
#             login(request, user)
#             messages.success(request, "Registration successful! Please complete your profile.")
#             return redirect('accounts:complete_profile')
#     else:
#         form = RegistrationForm()
    
#     return render(request, 'accounts/register.html', {
#         'form': form,
#         'title': 'Register'
#     })

# @login_required
# def complete_profile(request):
#     """Handle student profile completion"""
#     if request.user.role != CustomUser.Role.STUDENT:
#         messages.warning(request, "Only students need to complete this profile.")
#         return redirect('accounts:profile')
    
#     if request.method == 'POST':
#         form = StudentProfileForm(request.POST, instance=request.user)
#         if form.is_valid():
#             user = form.save(commit=False)
#             user.role = CustomUser.Role.STUDENT
#             user.save()
#             messages.success(request, "Profile completed successfully!")
#             return redirect('payments:payment_page')
#     else:
#         form = StudentProfileForm(instance=request.user)
    
#     return render(request, 'accounts/complete_profile.html', {
#         'form': form,
#         'title': 'Complete Profile'
#     })

# @login_required
# def profile(request):
#     """Display user profile"""
#     return render(request, 'accounts/profile.html', {
#         'user': request.user,
#         'title': 'My Profile'
#     })