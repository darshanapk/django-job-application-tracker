
from django.db.models.deletion import ProtectedError
from rest_framework import viewsets, filters, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from companies.models import Company
from api.serializers import CompanySerializer
from drf_spectacular.utils import (
    extend_schema_view,
    extend_schema,
    OpenApiParameter,
)

@extend_schema_view(
    retrieve=extend_schema(
        parameters=[
            OpenApiParameter(
                name='id',
                type=int,
                location=OpenApiParameter.PATH,
                description='Company ID',
            )
        ]
    )
)

class CompanyViewSet(viewsets.ModelViewSet):

    queryset = Company.objects.none()
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'industry', 'location']

    def get_queryset(self):
        return Company.objects.filter(
            user=self.request.user
        ).order_by('name')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def destroy(self, request, *args, **kwargs):

        company = self.get_object()

        try:
            company.delete()

        except ProtectedError:
            return Response(
                {
                    'error': 'Company cannot be deleted.',
                    'message': (
                        'This company has existing job applications. '
                        'Please remove or reassign those applications '
                        'before deleting the company.'
                    )
                },
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            {
                'message': 'Company deleted successfully.'
            },
            status=status.HTTP_200_OK
        )
