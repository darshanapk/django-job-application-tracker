
from django.utils import timezone
from rest_framework import serializers

from applications.models import JobApplication
from interviews.models import Interview


class InterviewSerializer(serializers.ModelSerializer):

    job_title = serializers.CharField(
        source='application.job_title',
        read_only=True
    )

    company_name = serializers.CharField(
        source='application.company.name',
        read_only=True
    )

    class Meta:

        model = Interview

        fields = [
            'id',
            'application',
            'job_title',
            'company_name',
            'round_name',
            'interview_date',
            'interview_mode',
            'meeting_link',
            'interviewer_name',
            'notes',
            'result',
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

    def validate(self, attrs):

        interview_date = attrs.get(
            'interview_date',
            getattr(self.instance, 'interview_date', None)
        )

        result = attrs.get(
            'result',
            getattr(self.instance, 'result', 'pending')
        )

        if (
            interview_date
            and interview_date > timezone.now()
            and result in ['passed', 'failed']
        ):

            raise serializers.ValidationError({
                'result': (
                    'A future interview can only have '
                    'Pending or Rescheduled result.'
                )
            })

        return attrs

    def validate_round_name(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                "Interview round name cannot be empty."
            )

        return value

    def validate_notes(self, value):

        return value.strip()
