
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.db.models.deletion import ProtectedError
from django.http import JsonResponse

from .models import Company
from .forms import CompanyForm



@login_required
def company_list(request):
    companies = Company.objects.filter(
        user=request.user
    ).annotate(
        application_count=Count('applications')
    ).order_by('name', 'pk')

    search = request.GET.get('search', '').strip()

    if search:
        companies = companies.filter(
            Q(name__icontains=search) |
            Q(location__icontains=search) |
            Q(industry__icontains=search)
        )

    paginator = Paginator(companies, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'page_range': paginator.get_elided_page_range(
            number=page_obj.number
        ),
        'search': search,
    }

    return render(
        request,
        'companies/company_list.html',
        context
    )



@login_required
def company_create(request):
    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        form = CompanyForm(request.POST, user=request.user)

        if form.is_valid():
            company = form.save(commit=False)
            company.user = request.user
            company.save()

            messages.success(request, 'Company added successfully!')

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Company added successfully!',
                    'company_id': company.pk,
                    'redirect_url': redirect('company_list').url,
                })

            return redirect('company_list')

        if is_ajax:
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
            }, status=400)

    else:
        form = CompanyForm(user=request.user)

    return render(
        request,
        'companies/company_form.html',
        {'form': form, 'title': 'Add Company'}
    )


@login_required
def company_update(request, pk):
    company = get_object_or_404(
        Company,
        pk=pk,
        user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        form = CompanyForm(
            request.POST,
            instance=company,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(request, 'Company updated successfully!')

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Company updated successfully!',
                    'company_id': company.pk,
                    'redirect_url': redirect('company_list').url,
                })

            return redirect('company_list')

        if is_ajax:
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
            }, status=400)

    else:
        form = CompanyForm(
            instance=company,
            user=request.user
        )

    return render(
        request,
        'companies/company_form.html',
        {
            'form': form,
            'title': 'Edit Company',
            'company': company
        }
    )


@login_required
def company_detail(request, pk):
    company = get_object_or_404(
        Company,
        pk=pk,
        user=request.user
    )

    applications = company.applications.filter(
        user=request.user
    ).order_by('-created_at')

    context = {
        'company': company,
        'applications': applications,
        'total_applications': applications.count()
    }

    return render(
        request,
        'companies/company_detail.html',
        context
    )


@login_required
def company_delete(request, pk):
    company = get_object_or_404(
        Company,
        pk=pk,
        user=request.user
    )

    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if request.method == 'POST':
        try:
            company.delete()

            messages.success(request, 'Company deleted successfully!')

            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Company deleted successfully!',
                    'redirect_url': redirect('company_list').url,
                })

        except ProtectedError:
            error_message = (
                'This company has job applications. '
                'Delete or reassign those applications first.'
            )

            if is_ajax:
                return JsonResponse({
                    'success': False,
                    'message': error_message,
                }, status=409)

            messages.error(request, error_message)

        return redirect('company_list')

    return render(
        request,
        'companies/company_confirm_delete.html',
        {'company': company}
    )
