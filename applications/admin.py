from django.contrib import admin
from .models import JobApplication, FollowUp


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'job_title', 'company', 'user',
        'status', 'work_mode', 'applied_date'
    )
    list_filter = ('status', 'work_mode', 'job_type')
    search_fields = ('job_title', 'company__name')


@admin.register(FollowUp)
class FollowUpAdmin(admin.ModelAdmin):
    list_display = (
        'application', 'followup_date', 'is_completed'
    )
    list_filter = ('is_completed',)