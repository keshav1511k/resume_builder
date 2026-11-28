from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme
from .models import *
import re

User = get_user_model()

# ----------------- nav_profile View ---------------------- #

def nav_profile(request):
    profile_pic, _ = Profile_pic.objects.get_or_create(user=request.user)
    return profile_pic

def _validate_password_strength(password):
    if len(password) < 8:
        return 'Password must contain at least 8 characters.'
    if not re.search(r'[A-Z]', password):
        return 'Password must contain at least one uppercase letter.'
    if not re.search(r'[a-z]', password):
        return 'Password must contain at least one lowercase letter.'
    if not re.search(r'[0-9]', password):
        return 'Password must contain at least one digit.'
    if not re.search(r'[^A-Za-z0-9]', password):
        return 'Password must contain at least one special character.'
    return None


# ----------------- Register View ---------------------- #

def register(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password')
        pimage = request.FILES.get('pimage')

        phone = request.POST.get('phone', '').strip()
        gender = request.POST.get('gender', 'Other')
        date_of_birth = request.POST.get('date_of_birth') or None

        if not username or not email or not password:
            messages.error(request, 'Username, email, and password are required.')
            return redirect('register')

        if confirm_password is not None and password != confirm_password:
            messages.error(request, 'Password and Confirm Password do not match.')
            return redirect('register')

        password_error = _validate_password_strength(password)
        if password_error:
            messages.error(request, password_error)
            return redirect('register')
        
# ----------------- Check Username ----------------- #
        try:
            u = User.objects.get(username=username)
            return render(
                request,
                'register.html',
                {'error': True}
            )
        except User.DoesNotExist:
            a = User.objects.create_user(
                first_name=first_name,
                last_name=last_name,
                username=username,
                email=email,
                password=password,
                phone=phone,
                gender=gender,
                date_of_birth=date_of_birth
            )
# ----------------- Create Profile Picture ----------------- #
            Profile_pic.objects.create(
                user=a,
                pimage=pimage if pimage else 'ferrari.jpg',
            )
        return redirect('userlogin')

    return render(request, 'register.html')

# ----------------- User Login View ---------------------- #

def userlogin(request):

    if request.method == 'POST':
        identifier = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(
            username=identifier,
            password=password
        )
        if not user and '@' in identifier:
            matched_user = User.objects.filter(email__iexact=identifier).first()
            if matched_user:
                user = authenticate(
                    username=matched_user.username,
                    password=password
                )
        if user:
            login(request, user)
            messages.success(
                request,
                'Logged in Successfully'
            )
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboard')
        else:
            messages.error(
                request,
                'Username or the Password is incorrect'
            )
            return redirect('userlogin')
    return render(request, 'userlogin.html')

# ----------------- User Logout View ---------------------- #

def userlogout(request):
    logout(request)
    messages.success(
        request,
        'Successfully Logged Out..!'
    )
    return redirect('userlogin')


# ----------------- Profile View ---------------------- #

@login_required(login_url='userlogin')
def profile(request):
    p, _ = Profile_pic.objects.get_or_create(
        user=request.user
    )
    return render(
        request,
        'profile.html',
        {'p': p}
    )

# ----------------- Reset Password View ---------------------- #

@login_required(login_url='userlogin')
def reset_password(request):
    data = nav_profile(request)
    if request.method == 'POST':
        if 'old_password' in request.POST:
            old_password = request.POST.get('old_password', '')
            user = authenticate(username=request.user.username, password=old_password)
            if user:
                request.session['reset_password_verified'] = True
                messages.success(request, 'Enter the new Password..!')
                return render(request,'reset_password.html',{'new': True})
            else:
                messages.error(request, 'Entered the wrong old password!')
                return redirect('reset_password')

        if 'new_password' in request.POST:
            if not request.session.get('reset_password_verified'):
                messages.error(request, 'Please verify your current password first.')
                return redirect('reset_password')

            new_password = request.POST.get('new_password', '')
            confirm_password = request.POST.get('confirm_password', '')
            user = User.objects.get(username=request.user.username)

            if new_password != confirm_password:
                messages.error(request, 'New password and confirm password not matched..!')
                return render(request, 'reset_password.html', {'new': True})

            if user.check_password(new_password):
                messages.error(request, 'New password and old password should not same...!')
                return render(request, 'reset_password.html', {'new': True})

            password_error = _validate_password_strength(new_password)
            if password_error:
                messages.error(request, password_error)
                return render(request, 'reset_password.html', {'new': True})

            user.set_password(new_password)
            user.save()
            request.session.pop('reset_password_verified', None)

            messages.success(request, 'Password reset Successfully....!')
            return redirect('userlogin')
        
    return render(request,'reset_password.html',{'p': data})

# -----------------Forget Password View---------------------- #

def forget_password(request):
    if request.method == 'POST':

        if 'username' in request.POST:
            identifier = request.POST.get('username', '').strip()

            u = User.objects.filter(username=identifier).first()
            if not u and '@' in identifier:
                u = User.objects.filter(email__iexact=identifier).first()

            if u:
                request.session['forget_password_username'] = u.username
                messages.success(request,'Enter the password:')
                return render(request,'forget_password.html',{'neww': True,'name': u})
            else:
                messages.error(request,'Account does not exist.')

        if 'new_password' in request.POST:
            new_password = request.POST.get('new_password', '')
            confirm_password = request.POST.get('confirm_password', '')
            username = request.session.get('forget_password_username')

            if not username:
                return redirect('forget_password')

            user = User.objects.filter(username=username).first()
            if not user:
                return redirect('forget_password')

            if new_password != confirm_password:
                messages.error(request, 'New password and confirm password not matched..!')
                return render(request, 'forget_password.html', {'neww': True, 'name': user})

            password_error = _validate_password_strength(new_password)
            if password_error:
                messages.error(request, password_error)
                return render(request, 'forget_password.html', {'neww': True, 'name': user})

            user.set_password(new_password)
            user.save()
            request.session.pop('forget_password_username', None)

            messages.success(request,'Password updated successfully.')
            return redirect('userlogin')
        
    return render(request,'forget_password.html')

# -----------------Update Profile View---------------------- #

@login_required(login_url='userlogin')
def update_profile(request):
    data = nav_profile(request)
    p, _ = Profile_pic.objects.get_or_create(
        user=request.user
    )
    user = request.user
    if request.method == "POST":
        new_username = request.POST.get("username", user.username).strip()
        if not new_username:
            messages.error(request, 'Username cannot be empty.')
            return redirect("update_profile")
        if User.objects.filter(username=new_username).exclude(id=user.id).exists():
            messages.error(request, 'That username is already taken.')
            return redirect("update_profile")

        user.username = new_username
        user.first_name = request.POST.get("first_name", "")
        user.last_name = request.POST.get("last_name", "")
        user.email = request.POST.get("email", "")
        user.phone = request.POST.get("phone", "")
        user.gender = request.POST.get("gender", user.gender)
        user.date_of_birth = request.POST.get("date_of_birth") or None
        user.save()
        pimage = request.FILES.get('pimage')
        p.pimage = pimage if pimage else p.pimage
        p.save()
        messages.success(
            request,
            'Profile updated successfully'
        )
        return redirect("profile")
    return render(
        request,
        "update_profile.html",
        {
            "user": user,
            "profile_pic": data
        }
    )


@login_required(login_url='userlogin')
def delete_account(request):
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, 'Your account has been permanently deleted.')
        return redirect('userlogin')

    return render(request, 'delete_account.html')