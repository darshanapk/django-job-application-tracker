# Job Application Tracker

A full-stack Django web application to manage job applications, companies, interviews, and follow-ups in one place.

## Overview

Job Application Tracker helps users organize and monitor their job search activities. It provides a responsive dashboard, application management, interview scheduling, follow-up tracking, and REST API integration.

## Features

- **User Authentication:** User registration, login, and logout.
- **Dashboard:** Application statistics, analytics, and recent activities.
- **Job Application Management:** Create, view, update, delete, search, and filter job applications.
- **Company Management:** Maintain company details associated with job applications.
- **Interview Management:** Schedule and manage interviews and their results.
- **Follow-up Management:** Track pending, upcoming, overdue, and completed follow-ups.
- **REST API:** API endpoints for applications, companies, interviews, follow-ups, and dashboard data.
- **API Documentation:** Interactive Swagger UI and ReDoc documentation.
- **AJAX Integration:** Perform supported operations without full-page reloads.
- **Search, Filters and Pagination:** Navigate records efficiently.
- **Data Isolation:** Users can access only their own records.
- **Responsive Design:** Bootstrap-based interface for desktop, tablet, and mobile devices.
### User Account & Profile Management
- User registration and secure login/logout
- View personal account profile
- Update first name, last name and email address
- Email uniqueness validation
- Change password with current-password verification
- Secure session handling after password change
- Login-protected profile pages


## Screenshots

### Dashboard
![Dashboard](static/images/dashboard.webp)

### Job Applications
![Applications](static/images/application.webp)

### Interview Management
![Interviews](static/images/interview.webp)

### REST API Documentation
![Swagger API Documentation](static/images/swagger.webp)


## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Programming language |
| Django 5.2.19 | Backend framework |
| Django REST Framework | REST API development |
| PostgreSQL | Database |
| Bootstrap 5 | Frontend styling |
| JavaScript | AJAX and frontend interactions |
| HTML5 / CSS3 | User interface |
| drf-spectacular | OpenAPI schema and API documentation |
| django-filter | API filtering |

## Project Structure

```text
job_application_tracker/
│
├── accounts/              # Authentication and user accounts
├── api/                   # REST API serializers, views and URLs
├── applications/          # Job application and follow-up management
├── companies/             # Company management
├── config/                # Django project configuration
├── dashboard/             # Dashboard and analytics
├── interviews/            # Interview management
│
├── static/
│   ├── css/
│   ├── images/
│   └── js/
│
├── templates/             # Django HTML templates
├── .env.example           # Environment variable template
├── .gitignore
├── manage.py
├── openapi_schema.yml
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/darshanapk/django-job-application-tracker.git
cd job_application_tracker
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with the actual repository URL.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Create a PostgreSQL database

Create a PostgreSQL database named:

```sql
CREATE DATABASE job_tracker_db;
```

Make sure PostgreSQL is running and that you have a database user with access to this database.

### 5. Configure environment variables

Create your local `.env` file by copying the example:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure your own values:

```ini
DJANGO_SECRET_KEY=generate_a_new_secret_key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=job_tracker_db
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
```

Generate a Django secret key with:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Never commit your `.env` file or expose your secret key and database password.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create an administrator account

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

## Application URLs

| Module | URL |
|---|---|
| Dashboard | `/` |
| Accounts | `/accounts/` |
| Job Applications | `/applications/` |
| Companies | `/companies/` |
| Interviews | `/interviews/` |
| Django Admin | `/admin/` |

## REST API Endpoints

| Module | Endpoint |
|---|---|
| Dashboard | `/api/dashboard/` |
| Companies | `/api/companies/` |
| Job Applications | `/api/applications/` |
| Follow-ups | `/api/followups/` |
| Interviews | `/api/interviews/` |

The API supports the configured REST framework operations, including CRUD operations and filtering where applicable. Authentication is required.

## API Documentation

Interactive API documentation is available after starting the development server.

- **Swagger UI:** `http://127.0.0.1:8000/api/docs/`
- **ReDoc:** `http://127.0.0.1:8000/api/redoc/`
- **OpenAPI Schema:** `http://127.0.0.1:8000/api/schema/`

## Testing

Run Django system checks:

```bash
python manage.py check
```

Run the API test suite:

```bash
python manage.py test api
```

## Security Notes

- Keep `.env` private and never upload it to GitHub.
- Use a strong, unique Django secret key.
- Do not use `DEBUG=True` in production.
- Configure production `ALLOWED_HOSTS` appropriately.
- Use secure database credentials.
- Configure HTTPS and Django production security settings before deployment.

## Future Enhancements

- Email notifications and reminders.
- Advanced job application analytics.
- Resume and document management.
- Cloud deployment.
- Additional reporting features.

## Author

Developed as a full-stack Django project to demonstrate Python, Django, PostgreSQL, REST API development, and frontend integration.