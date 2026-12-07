
from django.db import models
from applications.models import JobApplication


class Interview(models.Model):

    INTERVIEW_MODE_CHOICES = [
        ('online', 'Online'),
        ('offline', 'Offline'),
        ('phone', 'Phone'),
    ]

    RESULT_CHOICES = [
        ('pending', 'Pending'),
        ('passed', 'Passed'),
        ('failed', 'Failed'),
        ('rescheduled', 'Rescheduled'),
    ]

    application = models.ForeignKey(
        JobApplication,
        on_delete=models.CASCADE,
        related_name='interviews'
    )

    round_name = models.CharField(max_length=150)

    interview_date = models.DateTimeField()

    interview_mode = models.CharField(
        max_length=20,
        choices=INTERVIEW_MODE_CHOICES,
        default='online'
    )

    meeting_link = models.URLField(blank=True)

    interviewer_name = models.CharField(
        max_length=150,
        blank=True
    )

    notes = models.TextField(blank=True)

    result = models.CharField(
        max_length=20,
        choices=RESULT_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['interview_date']

    def __str__(self):
        return f"{self.round_name} - {self.application.job_title}"
