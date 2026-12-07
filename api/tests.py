
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from companies.models import Company
from applications.models import JobApplication
from applications.models import FollowUp
from interviews.models import Interview
from datetime import date
from django.utils import timezone
from datetime import timedelta

class CompanyAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

        self.other_user = User.objects.create_user(
            username='otheruser',
            password='testpass123'
        )

        self.client.force_authenticate(user=self.user)

        self.company_url = '/api/companies/'

        self.company = Company.objects.create(
            user=self.user,
            name='Infosys',
            website='https://www.infosys.com',
            location='Pune',
            industry='IT'
        )

    def test_get_companies(self):
        response = self.client.get(self.company_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_create_company(self):
        data = {
            'name': 'TCS',
            'website': 'https://www.tcs.com',
            'location': 'Mumbai',
            'industry': 'IT',
            'description': 'Technology company'
        }

        response = self.client.post(
            self.company_url,
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Company.objects.filter(
                user=self.user,
                name='TCS'
            ).exists()
        )

    def test_update_company(self):
        url = f'{self.company_url}{self.company.id}/'

        response = self.client.patch(
            url,
            {'location': 'Bangalore'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.company.refresh_from_db()
        self.assertEqual(self.company.location, 'Bangalore')

    def test_delete_company(self):
        url = f'{self.company_url}{self.company.id}/'

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(
            Company.objects.filter(id=self.company.id).exists()
        )

    def test_user_can_only_see_own_companies(self):
        Company.objects.create(
            user=self.other_user,
            name='Wipro'
        )

        response = self.client.get(self.company_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        company_names = [
            item['name'] for item in response.data['results']
        ]

        self.assertIn('Infosys', company_names)
        self.assertNotIn('Wipro', company_names)

    def test_duplicate_company_name_not_allowed(self):
        data = {
            'name': 'Infosys'
        }

        response = self.client.post(
            self.company_url,
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )


class JobApplicationAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='jobtestuser',
            password='testpass123'
        )

        self.other_user = User.objects.create_user(
            username='otherjobuser',
            password='testpass123'
        )

        self.client.force_authenticate(user=self.user)

        self.company = Company.objects.create(
            user=self.user,
            name='Infosys'
        )

        self.other_company = Company.objects.create(
            user=self.other_user,
            name='Wipro'
        )

        self.application_url = '/api/applications/'

        self.application = JobApplication.objects.create(
            user=self.user,
            company=self.company,
            job_title='PHP Developer',
            job_type='full_time',
            work_mode='remote',
            status='applied'
        )

    def test_get_applications(self):
        response = self.client.get(self.application_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_create_application(self):
        data = {
            'company': self.company.id,
            'job_title': 'Laravel Developer',
            'job_type': 'full_time',
            'work_mode': 'remote',
            'status': 'saved',
            'location': 'Remote'
        }

        response = self.client.post(
            self.application_url,
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            JobApplication.objects.filter(
                user=self.user,
                job_title='Laravel Developer'
            ).exists()
        )

    def test_update_application(self):
        url = f'{self.application_url}{self.application.id}/'

        response = self.client.patch(
            url,
            {
                'job_title': 'Senior PHP Developer',
                'status': 'interview'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.application.refresh_from_db()

        self.assertEqual(
            self.application.job_title,
            'Senior PHP Developer'
        )

        self.assertEqual(self.application.status, 'interview')

    def test_delete_application(self):
        url = f'{self.application_url}{self.application.id}/'

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.assertFalse(
            JobApplication.objects.filter(
                id=self.application.id
            ).exists()
        )

    def test_filter_applications_by_status(self):
        JobApplication.objects.create(
            user=self.user,
            company=self.company,
            job_title='Python Developer',
            status='interview'
        )

        response = self.client.get(
            self.application_url,
            {'status': 'interview'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['status'],
            'interview'
        )

    def test_filter_applications_by_job_type(self):
        JobApplication.objects.create(
            user=self.user,
            company=self.company,
            job_title='Contract Developer',
            job_type='contract'
        )

        response = self.client.get(
            self.application_url,
            {'job_type': 'contract'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_filter_applications_by_work_mode(self):
        JobApplication.objects.create(
            user=self.user,
            company=self.company,
            job_title='Onsite Developer',
            work_mode='onsite'
        )

        response = self.client.get(
            self.application_url,
            {'work_mode': 'onsite'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_user_can_only_see_own_applications(self):
        JobApplication.objects.create(
            user=self.other_user,
            company=self.other_company,
            job_title='Other User Application'
        )

        response = self.client.get(self.application_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        job_titles = [
            item['job_title']
            for item in response.data['results']
        ]

        self.assertIn('PHP Developer', job_titles)
        self.assertNotIn('Other User Application', job_titles)

    def test_other_users_company_not_allowed(self):
        data = {
            'company': self.other_company.id,
            'job_title': 'Backend Developer',
            'job_type': 'full_time',
            'work_mode': 'remote',
            'status': 'saved'
        }

        response = self.client.post(
            self.application_url,
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )


class FollowUpAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='followuptestuser',
            password='testpass123'
        )

        self.other_user = User.objects.create_user(
            username='otherfollowupuser',
            password='testpass123'
        )

        self.client.force_authenticate(user=self.user)

        self.company = Company.objects.create(
            user=self.user,
            name='Infosys'
        )

        self.application = JobApplication.objects.create(
            user=self.user,
            company=self.company,
            job_title='PHP Developer'
        )

        self.other_company = Company.objects.create(
            user=self.other_user,
            name='Wipro'
        )

        self.other_application = JobApplication.objects.create(
            user=self.other_user,
            company=self.other_company,
            job_title='Python Developer'
        )

        self.followup_url = '/api/followups/'

        self.followup = FollowUp.objects.create(
            application=self.application,
            followup_date='2026-12-10',
            notes='Contact recruiter',
            is_completed=False
        )

    def test_get_followups(self):
        response = self.client.get(self.followup_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_create_followup(self):
        data = {
            'application': self.application.id,
            'followup_date': '2026-12-15',
            'notes': 'Check application status',
            'is_completed': False
        }

        response = self.client.post(
            self.followup_url,
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            FollowUp.objects.filter(
                application=self.application,
                followup_date='2026-12-15'
            ).exists()
        )

    def test_update_followup(self):
        url = f'{self.followup_url}{self.followup.id}/'

        response = self.client.patch(
            url,
            {
                'notes': 'Recruiter contacted successfully',
                'is_completed': True
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.followup.refresh_from_db()

        self.assertEqual(
            self.followup.notes,
            'Recruiter contacted successfully'
        )

        self.assertTrue(self.followup.is_completed)

    def test_delete_followup(self):
        url = f'{self.followup_url}{self.followup.id}/'

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.assertFalse(
            FollowUp.objects.filter(id=self.followup.id).exists()
        )

    def test_filter_completed_followups(self):
        self.followup.is_completed = True
        self.followup.save()

        response = self.client.get(
            self.followup_url,
            {'completed': 'true'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_filter_pending_followups(self):
        response = self.client.get(
            self.followup_url,
            {'completed': 'false'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_filter_followups_by_date(self):
        response = self.client.get(
            self.followup_url,
            {'date': '2026-12-10'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_user_can_only_see_own_followups(self):
        FollowUp.objects.create(
            application=self.other_application,
            followup_date='2026-12-12',
            notes='Other user follow-up'
        )

        response = self.client.get(self.followup_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

        self.assertEqual(
            response.data['results'][0]['application'],
            self.application.id
        )

    def test_other_users_application_not_allowed(self):
        data = {
            'application': self.other_application.id,
            'followup_date': '2026-12-20',
            'notes': 'Unauthorized follow-up'
        }

        response = self.client.post(
            self.followup_url,
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )


class InterviewAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='interviewtestuser',
            password='testpass123'
        )

        self.other_user = User.objects.create_user(
            username='otherinterviewuser',
            password='testpass123'
        )

        self.client.force_authenticate(user=self.user)

        self.company = Company.objects.create(
            user=self.user,
            name='Infosys'
        )

        self.application = JobApplication.objects.create(
            user=self.user,
            company=self.company,
            job_title='Senior PHP Developer'
        )

        self.other_company = Company.objects.create(
            user=self.other_user,
            name='Wipro'
        )

        self.other_application = JobApplication.objects.create(
            user=self.other_user,
            company=self.other_company,
            job_title='Python Developer'
        )

        self.interview_url = '/api/interviews/'

        self.future_date = timezone.now() + timedelta(days=5)

        self.interview = Interview.objects.create(
            application=self.application,
            round_name='Technical Round',
            interview_date=self.future_date,
            interview_mode='online',
            result='pending'
        )

    def test_get_interviews(self):
        response = self.client.get(self.interview_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_create_interview(self):
        data = {
            'application': self.application.id,
            'round_name': 'HR Round',
            'interview_date': (
                self.future_date + timedelta(days=1)
            ).isoformat(),
            'interview_mode': 'online',
            'result': 'pending',
            'interviewer_name': 'HR Manager',
            'notes': 'Prepare for HR discussion'
        }

        response = self.client.post(
            self.interview_url,
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Interview.objects.filter(
                application=self.application,
                round_name='HR Round'
            ).exists()
        )

    def test_update_interview(self):
        url = f'{self.interview_url}{self.interview.id}/'

        response = self.client.patch(
            url,
            {
                'round_name': 'Final Technical Round',
                'interview_mode': 'phone'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.interview.refresh_from_db()

        self.assertEqual(
            self.interview.round_name,
            'Final Technical Round'
        )

        self.assertEqual(self.interview.interview_mode, 'phone')

    def test_delete_interview(self):
        url = f'{self.interview_url}{self.interview.id}/'

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Interview.objects.filter(
                id=self.interview.id
            ).exists()
        )

    def test_filter_interviews_by_result(self):
        response = self.client.get(
            self.interview_url,
            {'result': 'pending'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_filter_interviews_by_mode(self):
        response = self.client.get(
            self.interview_url,
            {'mode': 'online'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_filter_interviews_by_application(self):
        response = self.client.get(
            self.interview_url,
            {'application': self.application.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_user_can_only_see_own_interviews(self):
        Interview.objects.create(
            application=self.other_application,
            round_name='Other User Interview',
            interview_date=self.future_date,
            result='pending'
        )

        response = self.client.get(self.interview_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

        self.assertEqual(
            response.data['results'][0]['application'],
            self.application.id
        )

    def test_other_users_application_not_allowed(self):
        data = {
            'application': self.other_application.id,
            'round_name': 'Unauthorized Interview',
            'interview_date': self.future_date.isoformat(),
            'interview_mode': 'online',
            'result': 'pending'
        }

        response = self.client.post(
            self.interview_url,
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_future_interview_cannot_be_marked_passed(self):
        url = f'{self.interview_url}{self.interview.id}/'

        response = self.client.patch(
            url,
            {'result': 'passed'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('result', response.data)

    def test_future_interview_cannot_be_marked_failed(self):
        url = f'{self.interview_url}{self.interview.id}/'

        response = self.client.patch(
            url,
            {'result': 'failed'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('result', response.data)

    def test_future_interview_can_be_rescheduled(self):
        url = f'{self.interview_url}{self.interview.id}/'

        response = self.client.patch(
            url,
            {'result': 'rescheduled'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.interview.refresh_from_db()

        self.assertEqual(
            self.interview.result,
            'rescheduled'
        )


class APIAuthenticationTestCase(APITestCase):

    def setUp(self):
        self.client.force_authenticate(user=None)

    def test_companies_requires_authentication(self):
        response = self.client.get('/api/companies/')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_applications_requires_authentication(self):
        response = self.client.get('/api/applications/')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_followups_requires_authentication(self):
        response = self.client.get('/api/followups/')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_interviews_requires_authentication(self):
        response = self.client.get('/api/interviews/')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_company_creation_requires_authentication(self):
        response = self.client.post(
            '/api/companies/',
            {'name': 'Unauthorized Company'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_application_creation_requires_authentication(self):
        response = self.client.post(
            '/api/applications/',
            {'job_title': 'Unauthorized Job'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_followup_creation_requires_authentication(self):
        response = self.client.post(
            '/api/followups/',
            {'followup_date': '2026-12-20'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_interview_creation_requires_authentication(self):
        response = self.client.post(
            '/api/interviews/',
            {'round_name': 'Unauthorized Interview'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )


class APIUserDataIsolationTestCase(APITestCase):

    def setUp(self):
        self.user_a = User.objects.create_user(
            username='isolationuser_a',
            password='testpass123'
        )

        self.user_b = User.objects.create_user(
            username='isolationuser_b',
            password='testpass123'
        )

        self.company_a = Company.objects.create(
            user=self.user_a,
            name='Company A'
        )

        self.company_b = Company.objects.create(
            user=self.user_b,
            name='Company B'
        )

        self.application_a = JobApplication.objects.create(
            user=self.user_a,
            company=self.company_a,
            job_title='Developer A'
        )

        self.application_b = JobApplication.objects.create(
            user=self.user_b,
            company=self.company_b,
            job_title='Developer B'
        )

        self.followup_b = FollowUp.objects.create(
            application=self.application_b,
            followup_date='2026-12-20',
            notes='User B follow-up'
        )

        self.interview_b = Interview.objects.create(
            application=self.application_b,
            round_name='User B Interview',
            interview_date=timezone.now() + timedelta(days=5),
            result='pending'
        )

        # Authenticate as User A
        self.client.force_authenticate(user=self.user_a)

    # COMPANY ISOLATION

    def test_cannot_view_other_users_company(self):
        response = self.client.get(
            f'/api/companies/{self.company_b.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_update_other_users_company(self):
        response = self.client.patch(
            f'/api/companies/{self.company_b.id}/',
            {'name': 'Hacked Company'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.company_b.refresh_from_db()
        self.assertEqual(self.company_b.name, 'Company B')

    def test_cannot_delete_other_users_company(self):
        response = self.client.delete(
            f'/api/companies/{self.company_b.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.assertTrue(
            Company.objects.filter(id=self.company_b.id).exists()
        )

    # JOB APPLICATION ISOLATION

    def test_cannot_view_other_users_application(self):
        response = self.client.get(
            f'/api/applications/{self.application_b.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_update_other_users_application(self):
        response = self.client.patch(
            f'/api/applications/{self.application_b.id}/',
            {'job_title': 'Hacked Job'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.application_b.refresh_from_db()
        self.assertEqual(self.application_b.job_title, 'Developer B')

    def test_cannot_delete_other_users_application(self):
        response = self.client.delete(
            f'/api/applications/{self.application_b.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.assertTrue(
            JobApplication.objects.filter(
                id=self.application_b.id
            ).exists()
        )

    # FOLLOW-UP ISOLATION

    def test_cannot_view_other_users_followup(self):
        response = self.client.get(
            f'/api/followups/{self.followup_b.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_update_other_users_followup(self):
        response = self.client.patch(
            f'/api/followups/{self.followup_b.id}/',
            {'notes': 'Hacked follow-up'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.followup_b.refresh_from_db()
        self.assertEqual(self.followup_b.notes, 'User B follow-up')

    def test_cannot_delete_other_users_followup(self):
        response = self.client.delete(
            f'/api/followups/{self.followup_b.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.assertTrue(
            FollowUp.objects.filter(id=self.followup_b.id).exists()
        )

    # INTERVIEW ISOLATION

    def test_cannot_view_other_users_interview(self):
        response = self.client.get(
            f'/api/interviews/{self.interview_b.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_update_other_users_interview(self):
        response = self.client.patch(
            f'/api/interviews/{self.interview_b.id}/',
            {'round_name': 'Hacked Interview'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.interview_b.refresh_from_db()
        self.assertEqual(
            self.interview_b.round_name,
            'User B Interview'
        )

    def test_cannot_delete_other_users_interview(self):
        response = self.client.delete(
            f'/api/interviews/{self.interview_b.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.assertTrue(
            Interview.objects.filter(id=self.interview_b.id).exists()
        )


class APIValidationTestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='validationuser',
            password='testpass123'
        )

        self.client.force_authenticate(user=self.user)

        self.company = Company.objects.create(
            user=self.user,
            name='Infosys'
        )

        self.application = JobApplication.objects.create(
            user=self.user,
            company=self.company,
            job_title='PHP Developer'
        )

    def test_empty_job_title_not_allowed(self):
        response = self.client.post(
            '/api/applications/',
            {
                'company': self.company.id,
                'job_title': '   ',
                'status': 'saved'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('job_title', response.data)

    def test_invalid_job_status_not_allowed(self):
        response = self.client.post(
            '/api/applications/',
            {
                'company': self.company.id,
                'job_title': 'Laravel Developer',
                'status': 'invalid_status'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_job_type_not_allowed(self):
        response = self.client.post(
            '/api/applications/',
            {
                'company': self.company.id,
                'job_title': 'Laravel Developer',
                'job_type': 'invalid_type'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_work_mode_not_allowed(self):
        response = self.client.post(
            '/api/applications/',
            {
                'company': self.company.id,
                'job_title': 'Laravel Developer',
                'work_mode': 'invalid_mode'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_empty_interview_round_name_not_allowed(self):
        response = self.client.post(
            '/api/interviews/',
            {
                'application': self.application.id,
                'round_name': '   ',
                'interview_date': (
                    timezone.now() + timedelta(days=5)
                ).isoformat(),
                'interview_mode': 'online',
                'result': 'pending'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('round_name', response.data)

    def test_invalid_interview_mode_not_allowed(self):
        response = self.client.post(
            '/api/interviews/',
            {
                'application': self.application.id,
                'round_name': 'Technical Round',
                'interview_date': (
                    timezone.now() + timedelta(days=5)
                ).isoformat(),
                'interview_mode': 'invalid_mode',
                'result': 'pending'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_followup_date_not_allowed(self):
        response = self.client.post(
            '/api/followups/',
            {
                'application': self.application.id,
                'followup_date': 'invalid-date',
                'notes': 'Test follow-up'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
