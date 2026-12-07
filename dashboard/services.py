
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.utils import timezone

from dateutil.relativedelta import relativedelta

from applications.models import JobApplication, FollowUp
from interviews.models import Interview


def get_dashboard_data(user):

    today = timezone.localdate()
    now = timezone.now()

    # 1. Application statistics

    applications = JobApplication.objects.filter(user=user)

    total_applications = applications.count()

    total_companies = applications.values(
        'company_id'
    ).distinct().count()

    total_offers = applications.filter(status='offered').count()

    total_selected = applications.filter(status='selected').count()

    total_rejected = applications.filter(status='rejected').count()

    total_interview_status = applications.filter(
        status='interview'
    ).count()

    # 2. Interview statistics

    interviews = Interview.objects.filter(
        application__user=user
    ).select_related(
        'application',
        'application__company'
    )

    total_interviews = interviews.count()

    upcoming_interviews = interviews.filter(
        interview_date__gte=now
    ).order_by('interview_date')[:5]

    completed_interviews = interviews.filter(
        interview_date__lt=now
    ).count()

    # 3. Follow-up statistics

    followups = FollowUp.objects.filter(
        application__user=user
    )

    pending_followups = followups.filter(is_completed=False)

    total_pending_followups = pending_followups.count()

    total_completed_followups = followups.filter(
        is_completed=True
    ).count()

    total_overdue_followups = pending_followups.filter(
        followup_date__lt=today
    ).count()

    upcoming_followups = pending_followups.filter(
        followup_date__gte=today
    ).select_related(
        'application',
        'application__company'
    ).order_by('followup_date')[:5]

    # 4. Application status chart

    status_counts = applications.values(
        'status'
    ).annotate(
        total=Count('id')
    )

    status_data_dict = {
        item['status']: item['total']
        for item in status_counts
    }

    status_labels = [
        label
        for value, label in JobApplication.STATUS_CHOICES
    ]

    status_values = [
        status_data_dict.get(value, 0)
        for value, label in JobApplication.STATUS_CHOICES
    ]

    # 5. Monthly application chart

    six_months_ago = (
        today.replace(day=1) - relativedelta(months=5)
    )

    monthly_counts = applications.filter(
        applied_date__gte=six_months_ago,
        applied_date__lte=today
    ).annotate(
        month=TruncMonth('applied_date')
    ).values(
        'month'
    ).annotate(
        total=Count('id')
    ).order_by('month')

    monthly_data_dict = {
        item['month'].strftime('%Y-%m'): item['total']
        for item in monthly_counts
    }

    monthly_labels = []
    monthly_values = []

    for i in range(6):

        month_date = (
            six_months_ago + relativedelta(months=i)
        )

        month_key = month_date.strftime('%Y-%m')

        monthly_labels.append(
            month_date.strftime('%b %Y')
        )

        monthly_values.append(
            monthly_data_dict.get(month_key, 0)
        )

    # 6. Recent applications

    recent_applications = applications.select_related(
        'company'
    ).order_by('-created_at')[:5]

    # 7. Return dashboard data

    return {
        'total_applications': total_applications,
        'total_companies': total_companies,
        'total_offers': total_offers,
        'total_selected': total_selected,
        'total_rejected': total_rejected,
        'total_interview_status': total_interview_status,

        'total_interviews': total_interviews,
        'upcoming_interviews': upcoming_interviews,
        'completed_interviews': completed_interviews,

        'total_pending_followups': total_pending_followups,
        'total_completed_followups': total_completed_followups,
        'total_overdue_followups': total_overdue_followups,
        'upcoming_followups': upcoming_followups,

        'status_labels': status_labels,
        'status_values': status_values,

        'monthly_labels': monthly_labels,
        'monthly_values': monthly_values,

        'recent_applications': recent_applications,
        'today': today,
    }
