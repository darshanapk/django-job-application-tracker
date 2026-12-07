
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib import messages

from .forms import (
    RegistrationForm,
    ProfileUpdateForm,
    StyledPasswordChangeForm
)


# --------------------------------------------------
# REGISTRATION
# --------------------------------------------------

def register_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                'Your account has been created successfully.'
            )

            login(request, user)

            return redirect('dashboard')

    else:
        form = RegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@login_required
def logout_view(request):

    if request.method == 'POST':
        logout(request)

        messages.success(
            request,
            'You have logged out successfully.'
        )

        return redirect('login')

    return redirect('dashboard')


# --------------------------------------------------
# VIEW PROFILE
# --------------------------------------------------

@login_required
def profile_view(request):

    return render(
        request,
        'accounts/profile.html',
        {'profile_user': request.user}
    )


# --------------------------------------------------
# EDIT PROFILE
# --------------------------------------------------

@login_required
def profile_edit_view(request):

    if request.method == 'POST':
        form = ProfileUpdateForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your profile has been updated successfully.'
            )

            return redirect('profile')

    else:
        form = ProfileUpdateForm(
            instance=request.user
        )

    return render(
        request,
        'accounts/profile_edit.html',
        {'form': form}
    )


# --------------------------------------------------
# CHANGE PASSWORD
# --------------------------------------------------

@login_required
def password_change_view(request):

    if request.method == 'POST':
        form = StyledPasswordChangeForm(
            request.user,
            request.POST
        )

        if form.is_valid():
            user = form.save()

            update_session_auth_hash(
                request,
                user
            )

            messages.success(
                request,
                'Your password has been changed successfully.'
            )

            return redirect('profile')

    else:
        form = StyledPasswordChangeForm(
            request.user
        )

    return render(
        request,
        'accounts/change_password.html',
        {'form': form}
    )
