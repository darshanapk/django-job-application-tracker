
from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated

from applications.models import FollowUp
from api.serializers import FollowUpSerializer
from drf_spectacular.utils import extend_schema_view, extend_schema, OpenApiParameter

@extend_schema_view(
    retrieve=extend_schema(
        parameters=[
            OpenApiParameter(
                name='id',
                type=int,
                location=OpenApiParameter.PATH,
                description='Follow-up ID',
            )
        ]
    ),
    update=extend_schema(
        parameters=[
            OpenApiParameter(
                name='id',
                type=int,
                location=OpenApiParameter.PATH,
                description='Follow-up ID',
            )
        ]
    ),
    partial_update=extend_schema(
        parameters=[
            OpenApiParameter(
                name='id',
                type=int,
                location=OpenApiParameter.PATH,
                description='Follow-up ID',
            )
        ]
    ),
    destroy=extend_schema(
        parameters=[
            OpenApiParameter(
                name='id',
                type=int,
                location=OpenApiParameter.PATH,
                description='Follow-up ID',
            )
        ]
    ),
)

class FollowUpViewSet(viewsets.ModelViewSet):

    queryset = FollowUp.objects.none()
    serializer_class = FollowUpSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [filters.SearchFilter]

    search_fields = [
        'application__job_title',
        'application__company__name',
    ]

    def get_queryset(self):

        queryset = FollowUp.objects.filter(
            application__user=self.request.user
        ).select_related(
            'application',
            'application__company'
        )

        # Filter by completion status
        completed = self.request.query_params.get('completed')

        if completed is not None:

            if completed.lower() in ['true', '1', 'yes']:
                queryset = queryset.filter(is_completed=True)

            elif completed.lower() in ['false', '0', 'no']:
                queryset = queryset.filter(is_completed=False)

        # Filter by follow-up date
        followup_date = self.request.query_params.get('date')

        if followup_date:
            queryset = queryset.filter(
                followup_date=followup_date
            )

        return queryset.order_by('followup_date')

    def perform_create(self, serializer):

        serializer.save()
