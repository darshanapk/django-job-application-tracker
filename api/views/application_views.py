
from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated

from applications.models import JobApplication
from api.serializers import JobApplicationSerializer


class JobApplicationViewSet(viewsets.ModelViewSet):
     
    queryset = JobApplication.objects.none()
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [filters.SearchFilter]

    search_fields = [
        'job_title',
        'company__name',
        'location',
        'source',
    ]

    def get_queryset(self):

        queryset = JobApplication.objects.filter(
            user=self.request.user
        ).select_related(
            'company'
        ).order_by('-created_at')

        # Filter by application status
        status_value = self.request.query_params.get('status')

        if status_value:
            queryset = queryset.filter(status=status_value)

        # Filter by job type
        job_type = self.request.query_params.get('job_type')

        if job_type:
            queryset = queryset.filter(job_type=job_type)

        # Filter by work mode
        work_mode = self.request.query_params.get('work_mode')

        if work_mode:
            queryset = queryset.filter(work_mode=work_mode)

        # Filter by company
        company_id = self.request.query_params.get('company')

        if company_id:
            queryset = queryset.filter(company_id=company_id)

        return queryset

    def perform_create(self, serializer):

        serializer.save(user=self.request.user)
