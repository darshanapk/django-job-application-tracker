
from rest_framework.routers import DefaultRouter
from django.urls import path

from api.views import (
    CompanyViewSet,
    JobApplicationViewSet,
    FollowUpViewSet,
    InterviewViewSet,
)

from dashboard.api_views import DashboardAPIView

router = DefaultRouter()

router.register(r'companies', CompanyViewSet, basename='company')
router.register(r'applications', JobApplicationViewSet, basename='application')
router.register(r'followups', FollowUpViewSet, basename='followup')
router.register(r'interviews', InterviewViewSet, basename='interview')

urlpatterns = [
    path('dashboard/', DashboardAPIView.as_view(), name='api-dashboard'),
] + router.urls
