
from django import forms
from .models import FollowUp, JobApplication
from companies.models import Company
from django.utils import timezone


class JobApplicationForm(forms.ModelForm):

    applied_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )

    class Meta:
        model = JobApplication

        fields = [
            'company',
            'job_title',
            'job_type',
            'work_mode',
            'location',
            'salary',
            'job_url',
            'source',
            'status',
            'applied_date',
            'job_description',
            'notes',
        ]

        widgets = {
            'company': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'job_title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter job title'
                }
            ),
            'job_type': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'work_mode': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'location': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Remote / Pune'
                }
            ),
            'salary': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. 60000 - 70000'
                }
            ),
            'job_url': forms.URLInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Job posting URL'
                }
            ),
            'source': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'LinkedIn, Naukri, Indeed'
                }
            ),
            'status': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'job_description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4
                }
            ),
            'notes': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3
                }
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['company'].queryset = (
                Company.objects.filter(user=user)
            )

class FollowUpForm(forms.ModelForm):

    class Meta:
        model = FollowUp

        fields = [
            'application',
            'followup_date',
            'notes',
            'is_completed',
        ]

        widgets = {
            'application': forms.Select(attrs={
                'class': 'form-select'
            }),

            'followup_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),

            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter follow-up notes'
            }),

            'is_completed': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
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

        followup_date = cleaned_data.get('followup_date')
        is_completed = cleaned_data.get('is_completed')

        if (
            followup_date
            and followup_date > timezone.localdate()
            and is_completed
        ):
            self.add_error(
                'is_completed',
                'Future follow-ups cannot be marked as completed.'
            )

        return cleaned_data