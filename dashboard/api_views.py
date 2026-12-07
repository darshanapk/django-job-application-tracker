
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from api.serializers import (
    JobApplicationSerializer,
    InterviewSerializer,
    FollowUpSerializer,
)

from .services import get_dashboard_data


class DashboardAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        data = get_dashboard_data(request.user)

        response_data = {

            # Application statistics

            'application_statistics': {
                'total_applications': data['total_applications'],
                'total_companies': data['total_companies'],
                'total_offers': data['total_offers'],
                'total_selected': data['total_selected'],
                'total_rejected': data['total_rejected'],
                'total_interview_status': data['total_interview_status'],
            },

            # Interview statistics

            'interview_statistics': {
                'total_interviews': data['total_interviews'],
                'completed_interviews': data['completed_interviews'],
            },

            # Follow-up statistics

            'followup_statistics': {
                'total_pending_followups': data['total_pending_followups'],
                'total_completed_followups': data['total_completed_followups'],
                'total_overdue_followups': data['total_overdue_followups'],
            },

            # Application status chart

            'application_status_chart': {
                'labels': data['status_labels'],
                'values': data['status_values'],
            },

            # Monthly application chart

            'monthly_applications_chart': {
                'labels': data['monthly_labels'],
                'values': data['monthly_values'],
            },

            # Recent applications

            'recent_applications': JobApplicationSerializer(
                data['recent_applications'],
                many=True,
                context={'request': request}
            ).data,

            # Upcoming interviews

            'upcoming_interviews': InterviewSerializer(
                data['upcoming_interviews'],
                many=True,
                context={'request': request}
            ).data,

            # Upcoming follow-ups

            'upcoming_followups': FollowUpSerializer(
                data['upcoming_followups'],
                many=True,
                context={'request': request}
            ).data,

            'today': data['today'],
        }

        return Response(response_data)
