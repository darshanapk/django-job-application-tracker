
from django import forms
from .models import Interview
from applications.models import JobApplication
from datetime import datetime, date
from django.utils import timezone


class InterviewForm(forms.ModelForm):

    interview_date = forms.DateTimeField(
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            format='%Y-%m-%dT%H:%M',
            attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }
        )
    )

    class Meta:
        model = Interview

        fields = [
            'application',
            'round_name',
            'interview_date',
            'interview_mode',
            'meeting_link',
            'interviewer_name',
            'result',
            'notes',
        ]

        widgets = {
            'application': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'round_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Technical Round 1'
                }
            ),

            'interview_mode': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'meeting_link': forms.URLInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'https://meet.google.com/...'
                }
            ),

            'interviewer_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter interviewer name'
                }
            ),

            'result': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'notes': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Interview feedback and notes'
                }
            ),
        }

    def __init__(self, *args, user=None, **kwargs):

        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['application'].queryset = (
                JobApplication.objects.filter(
                    user=user
                ).select_related('company')
            )
    def clean(self):

        cleaned_data = super().clean()

        interview_date = cleaned_data.get('interview_date')
        result = cleaned_data.get('result')

        if interview_date and result:

            if isinstance(interview_date, datetime):
                is_future = interview_date > timezone.now()
            else:
                is_future = interview_date > timezone.localdate()

            if is_future and result not in ['pending', 'rescheduled']:

                self.add_error(
                    'result',
                    'Future interviews can only have Pending or Rescheduled status.'
                )

        return cleaned_data
