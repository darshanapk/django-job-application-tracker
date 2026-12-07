
from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated

from interviews.models import Interview
from api.serializers import InterviewSerializer


class InterviewViewSet(viewsets.ModelViewSet):

    queryset = Interview.objects.none()
    serializer_class = InterviewSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [filters.SearchFilter]

    search_fields = [
        'round_name',
        'application__job_title',
        'application__company__name',
        'interviewer_name',
    ]

    def get_queryset(self):

        queryset = Interview.objects.filter(
            application__user=self.request.user
        ).select_related(
            'application',
            'application__company'
        )

        # Filter by interview result
        result = self.request.query_params.get('result')

        if result:
            queryset = queryset.filter(result=result)

        # Filter by interview mode
        mode = self.request.query_params.get('mode')

        if mode:
            queryset = queryset.filter(interview_mode=mode)

        # Filter by application
        application_id = self.request.query_params.get('application')

        if application_id:
            queryset = queryset.filter(
                application_id=application_id
            )

        return queryset.order_by('interview_date')
