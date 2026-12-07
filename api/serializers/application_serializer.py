
from rest_framework import serializers

from applications.models import JobApplication
from companies.models import Company


class JobApplicationSerializer(serializers.ModelSerializer):

    company_name = serializers.CharField(
        source='company.name',
        read_only=True
    )

    user = serializers.HiddenField(
        default=serializers.CurrentUserDefault()
    )

    class Meta:
        model = JobApplication

        fields = [
            'id',
            'user',
            'company',
            'company_name',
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
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
        ]

    def get_fields(self):

        fields = super().get_fields()

        request = self.context.get('request')

        if request and request.user.is_authenticated:

            fields['company'].queryset = Company.objects.filter(
                user=request.user
            )

        else:

            fields['company'].queryset = Company.objects.none()

        return fields

    def validate_job_title(self, value):

        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Job title cannot be empty."
            )

        return value
