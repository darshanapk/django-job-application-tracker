
from rest_framework import serializers

from applications.models import FollowUp, JobApplication


class FollowUpSerializer(serializers.ModelSerializer):

    job_title = serializers.CharField(
        source='application.job_title',
        read_only=True
    )

    company_name = serializers.CharField(
        source='application.company.name',
        read_only=True
    )

    class Meta:

        model = FollowUp

        fields = [
            'id',
            'application',
            'job_title',
            'company_name',
            'followup_date',
            'notes',
            'is_completed',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
        ]

    def get_fields(self):

        fields = super().get_fields()

        request = self.context.get('request')

        if request and request.user.is_authenticated:

            fields['application'].queryset = (
                JobApplication.objects.filter(
                    user=request.user
                )
            )

        else:

            fields['application'].queryset = (
                JobApplication.objects.none()
            )

        return fields

    def validate_notes(self, value):

        return value.strip()
