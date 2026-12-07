from django.contrib import admin
from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = (
        'round_name',
        'application',
        'interview_date',
        'interview_mode',
        'result'
    )
    list_filter = ('result', 'interview_mode')