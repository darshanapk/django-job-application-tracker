
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse

from .models import Interview
from .forms import InterviewForm



@login_required
def interview_list(request):
    interviews = Interview.objects.filter(
        application__user=request.user
    ).select_related(
        'application',
        'application__company'
    )

    search = request.GET.get('search', '').strip()

    if search:
        interviews = interviews.filter(
            Q(application__job_title__icontains=search) |
            Q(application__company__name__icontains=search) |
            Q(round_name__icontains=search) |
            Q(interviewer_name__icontains=search)
        )

    result = request.GET.get('result', '')

    if result:
        interviews = interviews.filter(result=result)

    interviews = interviews.order_by('-interview_date', '-pk')

    paginator = Paginator(interviews, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'page_range': paginator.get_elided_page_range(
            number=page_obj.number
        ),
        'search': search,
        'selected_result': result,
        'result_choices': Interview._meta.get_field('result').choices,
    }

    return render(
        request,
        'interviews/interview_list.html',
        context
    )



@login_required
def interview_create(request):
    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        form = InterviewForm(request.POST, user=request.user)

        if form.is_valid():
            interview = form.save()

            messages.success(
                request,
                'Interview scheduled successfully!'
            )

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Interview scheduled successfully!',
                    'interview_id': interview.pk,
                    'redirect_url': redirect('interview_list').url,
                })

            return redirect('interview_list')

        if is_ajax:
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
            }, status=400)

    else:
        form = InterviewForm(user=request.user)

    return render(
        request,
        'interviews/interview_form.html',
        {'form': form, 'title': 'Schedule Interview'}
    )


@login_required
def interview_update(request, pk):
    interview = get_object_or_404(
        Interview,
        pk=pk,
        application__user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        form = InterviewForm(
            request.POST,
            instance=interview,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Interview updated successfully!'
            )

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Interview updated successfully!',
                    'interview_id': interview.pk,
                    'redirect_url': redirect('interview_list').url,
                })

            return redirect('interview_list')

        if is_ajax:
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
            }, status=400)

    else:
        form = InterviewForm(
            instance=interview,
            user=request.user
        )

    return render(
        request,
        'interviews/interview_form.html',
        {'form': form, 'title': 'Edit Interview'}
    )


@login_required
def interview_delete(request, pk):
    interview = get_object_or_404(
        Interview,
        pk=pk,
        application__user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        interview_id = interview.pk
        interview.delete()

        messages.success(
            request,
            'Interview deleted successfully!'
        )

        if is_ajax:
            return JsonResponse({
                'success': True,
                'message': 'Interview deleted successfully!',
                'interview_id': interview_id,
                'redirect_url': redirect('interview_list').url,
            })

        return redirect('interview_list')

    return render(
        request,
        'interviews/interview_confirm_delete.html',
        {'interview': interview}
    )
