from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q

from accounts.models import User

from .models import HandoverEntry
from .forms import HandoverEntryForm, HandoverProgressForm

def can_manage_all(user):
    return user.role in (
        User.Role.ADMIN,
        User.Role.PROJECT_MANAGER
    )


def can_view_entry(user, entry):
    if can_manage_all(user):
        return True

    return (
        entry.created_by_id == user.pk
        or entry.assigned_to_id == user.pk
    )


def can_edit_entry(user, entry):
    if can_manage_all(user):
        return True

    return entry.created_by_id == user.pk


def can_update_progress(user, entry):
    return (
        user.role == User.Role.MEMBER
        and entry.assigned_to_id == user.pk
    )

def filter_handover_entries(entries, request):
    search_query = request.GET.get('q', '').strip()

    if search_query:
        entries = entries.filter(
            Q(title__icontains=search_query)
            | Q(task_description__icontains=search_query)
            | Q(created_by__username__icontains=search_query)
            | Q(assigned_to__username__icontains=search_query)
        )

    return entries, search_query


def paginate_entries(entries, request, per_page=10):
    paginator = Paginator(entries, per_page)
    return paginator.get_page(request.GET.get('page'))


@login_required
def handover_list(request):

    entries = HandoverEntry.objects.select_related(
        'created_by',
        'assigned_to'
    )

    if not can_manage_all(request.user):
        entries = entries.filter(
            Q(created_by=request.user)
            | Q(assigned_to=request.user)
        )

    entries, search_query = filter_handover_entries(
        entries,
        request
    )
    entries = paginate_entries(entries, request)

    return render(
        request,
        'handovers/handover_list.html',
        {
            'entries': entries,
            'search_query': search_query,
            'is_manager_or_admin': can_manage_all(request.user),
            'page_title': 'Handover Records',
            'page_description':
                'Manage and review project handover information.',
            'is_assigned_list': False,
            'is_history': False,
            'show_create_button': (
                request.user.role in (
                    User.Role.MEMBER,
                    User.Role.PROJECT_MANAGER
                )
            ),
        }
    )


@login_required
def assigned_handover_list(request):

    if request.user.role != User.Role.MEMBER:
        raise PermissionDenied(
            'You are not allowed to access this page.'
        )

    entries = HandoverEntry.objects.filter(
        assigned_to=request.user
    ).exclude(
        progress=HandoverEntry.Progress.COMPLETED
    ).select_related(
        'created_by',
        'assigned_to'
    )

    entries, search_query = filter_handover_entries(
        entries,
        request
    )
    entries = paginate_entries(entries, request)

    return render(
        request,
        'handovers/handover_list.html',
        {
            'entries': entries,
            'search_query': search_query,
            'page_title': 'Handover Information',
            'page_description':
                'Review your active assigned handovers, instructions, and pending responsibilities.',
            'is_manager_or_admin': False,
            'is_assigned_list': True,
            'is_history': False,
            'show_create_button': False,
        }
    )


@login_required
def handover_history(request):

    entries = HandoverEntry.objects.filter(
        progress=HandoverEntry.Progress.COMPLETED
    ).select_related(
        'created_by',
        'assigned_to'
    )

    if not can_manage_all(request.user):
        entries = entries.filter(
            Q(created_by=request.user)
            | Q(assigned_to=request.user)
        )

    entries, search_query = filter_handover_entries(
        entries,
        request
    )
    entries = paginate_entries(entries, request)

    return render(
        request,
        'handovers/handover_list.html',
        {
            'entries': entries,
            'search_query': search_query,
            'page_title': 'Handover History',
            'page_description':
                'Review completed handovers and previously transferred responsibilities.',
            'is_manager_or_admin': can_manage_all(request.user),
            'is_assigned_list': False,
            'is_history': True,
            'show_create_button': False,
        }
    )

@login_required
def handover_create(request):

    if request.user.role not in (
        User.Role.MEMBER,
        User.Role.PROJECT_MANAGER
    ):
        raise PermissionDenied(
            'You are not allowed to create handover records.'
        )

    if request.method == 'POST':

        form = HandoverEntryForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            with transaction.atomic():
                entry = form.save(commit=False)
                entry.created_by = request.user
                entry.save()

            messages.success(
                request,
                'Handover record created successfully!'
            )

            return redirect(
                'handovers:detail',
                pk=entry.pk
            )

        messages.error(
            request,
            'Please correct the errors below.'
        )

    else:

        form = HandoverEntryForm(
            user=request.user
        )

    return render(
        request,
        'handovers/handover_form.html',
        {
            'form': form,
            'page_title': 'Create Handover Record',
        }
    )

@login_required
def handover_detail(request, pk):

    entry = get_object_or_404(
        HandoverEntry.objects.select_related(
            'created_by',
            'assigned_to'
        ),
        pk=pk
    )

    if not can_view_entry(request.user, entry):
        raise PermissionDenied(
            'You are not allowed to view this handover record.'
        )

    return render(
        request,
        'handovers/handover_detail.html',
        {
            'entry': entry,
            'can_edit': can_edit_entry(request.user, entry),
            'can_update_progress': can_update_progress(
                request.user,
                entry
            ),
        }
    )

@login_required
def handover_progress_update(request, pk):

    entry = get_object_or_404(
        HandoverEntry,
        pk=pk
    )

    # Only the assigned member can update progress.
    if not can_update_progress(request.user, entry):
        raise PermissionDenied(
            'You are not allowed to update this handover progress.'
        )

    if request.method == 'POST':

        form = HandoverProgressForm(
            request.POST,
            instance=entry
        )

        if form.is_valid():

            with transaction.atomic():
                form.save()

            messages.success(
                request,
                'Handover progress updated successfully!'
            )

            return redirect(
                'handovers:detail',
                pk=entry.pk
            )

        messages.error(
            request,
            'Please correct the errors below.'
        )

    else:

        form = HandoverProgressForm(
            instance=entry
        )

    return render(
        request,
        'handovers/handover_progress_form.html',
        {
            'form': form,
            'entry': entry,
        }
    )

@login_required
def handover_update(request, pk):

    entry = get_object_or_404(
        HandoverEntry,
        pk=pk
    )

    if not can_edit_entry(request.user, entry):
        raise PermissionDenied(
            'You are not allowed to update this handover record.'
        )

    if request.method == 'POST':

        form = HandoverEntryForm(
            request.POST,
            instance=entry,
            user=request.user
        )

        if form.is_valid():

            with transaction.atomic():
                form.save()

            messages.success(
                request,
                'Handover record updated successfully!'
            )

            return redirect(
                'handovers:detail',
                pk=entry.pk
            )

        messages.error(
            request,
            'Please correct the errors below.'
        )

    else:

        form = HandoverEntryForm(
            instance=entry,
            user=request.user
        )

    return render(
        request,
        'handovers/handover_form.html',
        {
            'form': form,
            'page_title': 'Update Handover Record',
        }
    )

@login_required
def handover_delete(request, pk):

    entry = get_object_or_404(
        HandoverEntry,
        pk=pk
    )

    if not can_edit_entry(request.user, entry):
        raise PermissionDenied(
            'You are not allowed to delete this handover record.'
        )

    if request.method == 'POST':

        with transaction.atomic():
            entry.delete()

        messages.success(
            request,
            'Handover record deleted successfully!'
        )

        return redirect(
            'handovers:list'
        )

    return render(
        request,
        'handovers/handover_confirm_delete.html',
        {
            'entry': entry,
        }
    )