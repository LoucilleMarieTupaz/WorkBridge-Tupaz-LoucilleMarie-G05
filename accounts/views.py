from django.shortcuts import render, redirect, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q

from handovers.models import HandoverEntry

from .models import User
from .forms import RegistrationForm, ProfileUpdateForm, AdminUserUpdateForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                user = form.save()
            login(request, user)

            messages.success(
                request,
                'Your WorkBridge account has been created successfully!'
            )

            return redirect('accounts:dashboard')

        messages.error(
            request,
            'Please correct the errors below.'
        )

    else:
        form = RegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )

def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            messages.success(
                request,
                'You have successfully logged in to WorkBridge!'
            )

            return redirect('accounts:dashboard')

        else:
            messages.error(
                request,
                'Invalid username or password. Please try again.'
            )

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)

        messages.success(
            request,
            'You have successfully logged out.'
        )

        return redirect('accounts:login')

    return redirect('accounts:login')


@login_required
def dashboard_view(request):
    role = request.user.role

    role_dashboards = {
        'ADMIN': 'accounts:admin_dashboard',
        'PROJECT_MANAGER': 'accounts:manager_dashboard',
        'MEMBER': 'accounts:member_dashboard',
    }

    dashboard_url = role_dashboards.get(role)

    if dashboard_url:
        return redirect(dashboard_url)

    raise PermissionDenied(
        "Your account does not have a valid role."
    )


@login_required
def admin_dashboard(request):
    if request.user.role != 'ADMIN':
        raise PermissionDenied(
            "You are not authorized to access this page."
        )

    return render(request, 'accounts/admin_dashboard.html')


@login_required
def manager_dashboard(request):
    if request.user.role != 'PROJECT_MANAGER':
        raise PermissionDenied(
            "You are not authorized to access this page."
        )

    handovers = HandoverEntry.objects.all()

    return render(
        request,
        'accounts/manager_dashboard.html',
        {
            'total_handovers': handovers.count(),
            'active_handovers': handovers.exclude(
                progress=HandoverEntry.Progress.COMPLETED
            ).count(),
            'completed_handovers': handovers.filter(
                progress=HandoverEntry.Progress.COMPLETED
            ).count(),
            'unassigned_handovers': handovers.filter(
                assigned_to__isnull=True
            ).exclude(
                progress=HandoverEntry.Progress.COMPLETED
            ).count(),
        }
    )


@login_required
def member_dashboard(request):
    if request.user.role != 'MEMBER':
        raise PermissionDenied(
            "You are not authorized to access this page."
        )

    return render(request, 'accounts/member_dashboard.html')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            with transaction.atomic():
                form.save()

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('accounts:profile')

        messages.error(
            request,
            'Please correct the errors below.'
        )

    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(
        request,
        'accounts/profile.html',
        {'form': form}
    )

def home_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    return redirect('accounts:login')


@login_required
def user_list_view(request):
    if request.user.role != User.Role.ADMIN:
        raise PermissionDenied(
            "You are not authorized to manage user accounts."
        )

    users = User.objects.all().order_by('username')
    search_query = request.GET.get('q', '').strip()

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(role__icontains=search_query)
        )

    paginator = Paginator(users, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'accounts/user_list.html',
        {
            'users': page_obj,
            'search_query': search_query,
        }
    )


@login_required
def user_edit_view(request, pk):
    if request.user.role != User.Role.ADMIN:
        raise PermissionDenied(
            "You are not authorized to manage user accounts."
        )

    target_user = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        form = AdminUserUpdateForm(
            request.POST,
            instance=target_user,
            requesting_user=request.user,
        )

        if form.is_valid():
            with transaction.atomic():
                form.save()

            messages.success(
                request,
                f'Account "{target_user.username}" has been updated successfully!'
            )
            return redirect('accounts:user_list')

        messages.error(
            request,
            'Please correct the errors below.'
        )
    else:
        form = AdminUserUpdateForm(
            instance=target_user,
            requesting_user=request.user,
        )

    return render(
        request,
        'accounts/user_edit.html',
        {
            'form': form,
            'target_user': target_user,
        }
    )