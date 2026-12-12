# StageFlow

StageFlow is a Django-based internship and final-year-project management
information system for universities, students, companies, teachers, and
administrators.

## Technology

- Python 3.12
- Django 5.2 LTS
- Django ORM and Django authentication
- SQLite for local development
- PostgreSQL for production
- Django templates
- Bootstrap 5 and Bootstrap Icons
- Chart.js for later analytics dashboards
- python-dotenv for environment variables
- Waitress WSGI server for deployment

## Django Applications

| Application | Purpose |
|---|---|
| `accounts` | Custom user model, role support, authentication setup |
| `students` | Student profile, CV, academic information, and student dashboard |
| `companies` | Company profile, verification, and company dashboard |
| `internships` | Departments and internship offer management/search |
| `applications` | Applications, documents, status workflow |
| `supervision` | Assignments, reports, feedback, and evaluations |
| `notifications` | Internal notifications and read state |
| `core` | Shared templates, activity records, utilities, and public entry views |

## Requirements

- Python 3.12 recommended
- Git
- PostgreSQL 14 or newer for production

## Installation

```bat
cd C:\path\to\stageflow
py -3.12 -m venv .venv312
.venv312\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/> and the Django administration interface at
<http://127.0.0.1:8000/admin/>.

## Environment Configuration

Local defaults use SQLite. Copy `.env.example` to `.env`, then configure:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `SQLITE_NAME`
- PostgreSQL variables if `DB_ENGINE=django.db.backends.postgresql`

Never commit `.env`, database credentials, private uploads, or local databases.
In production, `DJANGO_DEBUG` defaults to false and true is rejected. Startup
requires PostgreSQL credentials, a secret key of at least 50 characters, an
explicit `DJANGO_ALLOWED_HOSTS` list, and a non-console `EMAIL_BACKEND` so
password reset links are not written to server logs. SMTP additionally needs
`EMAIL_HOST` and `DEFAULT_FROM_EMAIL`. Production security settings enable HTTPS
redirects, secure session/CSRF cookies, HSTS, content-type sniffing protection,
and frame restrictions.

## PostgreSQL

Set `DB_ENGINE=django.db.backends.postgresql` and provide `DB_NAME`, `DB_USER`,
`DB_PASSWORD`, `DB_HOST`, and `DB_PORT`. In production, also configure
`DB_SSLMODE` according to the database provider. Install PostgreSQL and create
a database and role before running migrations.

## Validation

```bat
python manage.py makemigrations --check --dry-run
python manage.py check
python manage.py test
python manage.py migrate
python manage.py check --deploy
```

## Authentication and Roles

- Student and company accounts register through public pages.
- Public registration ignores a submitted role and assigns only Student or Company.
- Company accounts start with `pending` verification and require administrator approval.
- Teacher accounts are created and authorized by administrators through Django admin.
- Each dashboard and profile view checks the server-side role.
- Password changes use Django's `PasswordChangeView`; password reset uses Django's
  signed, tokenized reset views and email templates.

## Student Module

Students can edit their own academic profile and skills, upload or replace a
PDF CV (maximum 5 MB), and download it through an authenticated view. Public
media serving is intentionally disabled for private CV files. Students can
search verified, active, unexpired offers, inspect details, apply once, view
their own application history, and withdraw pending or under-review applications.

## Company Module

Companies can edit their profile, manage internship offer drafts, and publish
offers after verification. Company offer routes are scoped to the current
company. Administrators can verify/reject company profiles from Django admin,
and company dashboard statistics are queried from actual offers/applications.

## Applications

Student applications are unique per offer. The server verifies deadlines,
company verification, and accepted position capacity. Company reviewers can
only access applicants for their own offers and can use server-validated status
transitions. Supporting PDFs and CVs are downloaded through authorization
checks rather than public media links. Important submission and status events
create internal notifications.

## Teacher Supervision

Administrators create teacher accounts and manage supervision assignments
through Django administration. An accepted application creates an internship
record. Assigned teachers can view their students' internship progress, review
PDF reports, request corrections with feedback, and submit evaluations.
Students can view their assigned supervisors and evaluations, submit reports,
and download their own report files. Report PDFs are validated and are never
served directly from public media URLs.

## Notifications

Authenticated users have a paginated notification history with unread counts,
individual read/unread controls, and a mark-all-read action. Every query and
state change is scoped to the signed-in recipient and state changes require
CSRF-protected POST requests. Application, report, and evaluation workflows
create in-app notifications for the relevant student, company, or supervisor.

## Administration and Activity

The role-protected administrator dashboard reports current user, company,
offer, application, internship, and report counts from the database. Django
administration provides user activation, company verification, verified-offer
publishing, supervision assignment, and application review actions. Application
status actions reuse the transactional workflow service. Successful signed-in
write requests are logged with the route, response status, remote IP, and
user-agent; request bodies are never recorded. Activity entries are read-only
in Django administration.

## Documentation

- [Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Database design](docs/database-design.md)
- [Deployment guide](docs/deployment.md)
- [UML diagrams](docs/uml/)
- [Development log](DEVELOPMENT_LOG.md)

## Future Improvements

- Private object storage for uploaded documents
- Provider-specific email deliverability and templates
- Advanced reporting and export
- Redis-backed cache and notification delivery
- Docker deployment
