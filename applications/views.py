
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.http import JsonResponse

from .models import JobApplication, FollowUp
from .forms import JobApplicationForm, FollowUpForm


# --------------------------------------------------
# JOB APPLICATION VIEWS
# --------------------------------------------------


@login_required
def application_list(request):
    applications = JobApplication.objects.filter(
        user=request.user
    ).select_related('company').order_by('-created_at', '-pk')

    search = request.GET.get('search', '').strip()

    if search:
        applications = applications.filter(
            Q(job_title__icontains=search) |
            Q(company__name__icontains=search) |
            Q(location__icontains=search)
        )

    status = request.GET.get('status', '')

    if status:
        applications = applications.filter(status=status)

    paginator = Paginator(applications, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'page_range': paginator.get_elided_page_range(
            number=page_obj.number
        ),
        'search': search,
        'selected_status': status,
        'status_choices': JobApplication.STATUS_CHOICES,
    }

    return render(
        request,
        'applications/application_list.html',
        context
    )



@login_required
def application_create(request):
    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        form = JobApplicationForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()

            messages.success(
                request,
                'Job application added successfully!'
            )

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Job application added successfully!',
                    'application_id': application.pk,
                    'redirect_url': redirect('application_list').url,
                })

            return redirect('application_list')

        if is_ajax:
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
            }, status=400)

    else:
        form = JobApplicationForm(user=request.user)

    return render(
        request,
        'applications/application_form.html',
        {
            'form': form,
            'title': 'Add Job Application'
        }
    )


@login_required
def application_update(request, pk):
    application = get_object_or_404(
        JobApplication,
        pk=pk,
        user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        form = JobApplicationForm(
            request.POST,
            instance=application,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Job application updated successfully!'
            )

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Job application updated successfully!',
                    'application_id': application.pk,
                    'redirect_url': redirect('application_list').url,
                })

            return redirect('application_list')

        if is_ajax:
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
            }, status=400)

    else:
        form = JobApplicationForm(
            instance=application,
            user=request.user
        )

    return render(
        request,
        'applications/application_form.html',
        {
            'form': form,
            'title': 'Edit Job Application'
        }
    )


@login_required
def application_delete(request, pk):
    application = get_object_or_404(
        JobApplication,
        pk=pk,
        user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        application_id = application.pk
        application.delete()

        messages.success(
            request,
            'Job application deleted successfully!'
        )

        if is_ajax:
            return JsonResponse({
                'success': True,
                'message': 'Job application deleted successfully!',
                'application_id': application_id,
                'redirect_url': redirect('application_list').url,
            })

        return redirect('application_list')

    return render(
        request,
        'applications/application_confirm_delete.html',
        {'application': application}
    )


# --------------------------------------------------
# FOLLOW-UP VIEWS
# --------------------------------------------------


@login_required
def followup_list(request):
    followups = FollowUp.objects.filter(
        application__user=request.user
    ).select_related(
        'application',
        'application__company'
    )

    today = timezone.localdate()

    search = request.GET.get('search', '').strip()

    if search:
        followups = followups.filter(
            Q(application__job_title__icontains=search) |
            Q(application__company__name__icontains=search) |
            Q(notes__icontains=search)
        )

    status = request.GET.get('status', 'all')

    if status == 'pending':
        # All incomplete follow-ups, including overdue ones.
        followups = followups.filter(
            is_completed=False
        )

    elif status == 'completed':
        followups = followups.filter(
            is_completed=True
        )

    elif status == 'overdue':
        followups = followups.filter(
            is_completed=False,
            followup_date__lt=today
        )

    elif status == 'upcoming':
        followups = followups.filter(
            is_completed=False,
            followup_date__gte=today
        )

    followups = followups.order_by('followup_date', 'pk')

    paginator = Paginator(followups, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'page_range': paginator.get_elided_page_range(
            number=page_obj.number
        ),
        'search': search,
        'selected_status': status,
        'today': today,
    }

    return render(
        request,
        'followups/followup_list.html',
        context
    )


@login_required
def followup_create(request):
    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        form = FollowUpForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():
            followup = form.save()

            messages.success(
                request,
                'Follow-up added successfully!'
            )

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Follow-up added successfully!',
                    'followup_id': followup.pk,
                    'redirect_url': redirect('followup_list').url,
                })

            return redirect('followup_list')

        if is_ajax:
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
            }, status=400)

    else:
        form = FollowUpForm(user=request.user)

        application_id = request.GET.get('application')

        if application_id:
            form.fields['application'].initial = application_id

    return render(
        request,
        'followups/followup_form.html',
        {
            'form': form,
            'title': 'Add Follow-up'
        }
    )


@login_required
def followup_update(request, pk):
    followup = get_object_or_404(
        FollowUp,
        pk=pk,
        application__user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        form = FollowUpForm(
            request.POST,
            instance=followup,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Follow-up updated successfully!'
            )

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Follow-up updated successfully!',
                    'followup_id': followup.pk,
                    'redirect_url': redirect('followup_list').url,
                })

            return redirect('followup_list')

        if is_ajax:
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
            }, status=400)

    else:
        form = FollowUpForm(
            instance=followup,
            user=request.user
        )

    return render(
        request,
        'followups/followup_form.html',
        {
            'form': form,
            'title': 'Edit Follow-up'
        }
    )


@login_required
def followup_delete(request, pk):
    followup = get_object_or_404(
        FollowUp,
        pk=pk,
        application__user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        followup_id = followup.pk
        followup.delete()

        messages.success(
            request,
            'Follow-up deleted successfully!'
        )

        if is_ajax:
            return JsonResponse({
                'success': True,
                'message': 'Follow-up deleted successfully!',
                'followup_id': followup_id,
                'redirect_url': redirect('followup_list').url,
            })

        return redirect('followup_list')

    return render(
        request,
        'followups/followup_confirm_delete.html',
        {'followup': followup}
    )


@login_required
@require_POST
def followup_complete(request, pk):
    followup = get_object_or_404(
        FollowUp,
        pk=pk,
        application__user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    # Prevent future follow-ups from being marked completed.
    if (
        not followup.is_completed
        and followup.followup_date > timezone.localdate()
    ):
        error_message = (
            'Future follow-ups cannot be marked as completed.'
        )

        if is_ajax:
            return JsonResponse({
                'success': False,
                'message': error_message,
            }, status=400)

        messages.error(request, error_message)
        return redirect('followup_list')

    followup.is_completed = not followup.is_completed
    followup.save(update_fields=['is_completed'])

    if followup.is_completed:
        success_message = 'Follow-up marked as completed!'
        messages.success(request, success_message)
    else:
        success_message = 'Follow-up marked as pending!'
        messages.info(request, success_message)

    if is_ajax:
        return JsonResponse({
            'success': True,
            'message': success_message,
            'followup_id': followup.pk,
            'redirect_url': redirect('followup_list').url,
        })

    return redirect('followup_list')
