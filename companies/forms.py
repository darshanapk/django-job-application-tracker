
from django import forms
from .models import Company


class CompanyForm(forms.ModelForm):

    class Meta:
        model = Company

        fields = [
            'name',
            'website',
            'location',
            'industry',
            'description',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter company name'
            }),

            'website': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com'
            }),

            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Pune, India'
            }),

            'industry': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. IT, Software Development'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter company description'
            }),
        }

    def clean_name(self):
        name = self.cleaned_data['name'].strip()

        existing = Company.objects.filter(
            user=self.user,
            name__iexact=name
        )

        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)

        if existing.exists():
            raise forms.ValidationError(
                'You have already added this company.'
            )

        return name

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
