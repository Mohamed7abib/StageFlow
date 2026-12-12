# StageFlow Development Log

## Phase 1 — Requirements Analysis

**Status:** Complete

**Completed work**
- Inspected the workspace and confirmed the project directory is initially empty.
- Established the project scope and actor model.
- Identified functional and non-functional requirements.
- Documented mandatory workflow and security business rules.
- Proposed the Django application architecture.
- Added an initial Django/Python-focused `.gitignore`.
- Added VS Code shell tasks for environment inspection and Git initialization.

**Environment observations**
- Python environment configured at `.venv`.
- Configured Python: 3.15.2.
- Initial virtual environment package set contains `pip`; Django and project
  dependencies are not installed yet.
- Git and GitHub CLI availability must be verified before repository creation
  and push.

**Phase 1 artifacts**
- `docs/requirements.md`

**Next phase**
- Project initialization and Django scaffolding.

## Phase 3 — Project Initialization

**Status:** Complete

**Completed work**
- Inspected and preserved Phase 1 and Phase 2 documentation.
- Identified Python 3.15 as unsuitable for the initial stable Django stack.
- Selected Python 3.12 and Django 5.2 LTS.
- Created `.venv312`, installed Django, python-dotenv, and PostgreSQL support.
- Scaffolded the Django project and all required applications.
- Added environment-driven settings, SQLite defaults, and PostgreSQL support.
- Added the custom role-based `accounts.User` model before first migrations.
- Added template, static, and media directory configuration.
- Added `.env.example` and `requirements.txt`.

**Next validation**
- None; Phase 3 validation completed.

**Validation**
- Django 5.2.20 runs on Python 3.12.
- `accounts.0001_initial` was generated and applied.
- `python manage.py check`: 0 issues.
- `python manage.py test accounts core`: passed.
- `python manage.py makemigrations --check --dry-run`: no changes detected.
- Development server returned HTTP 200 for `/`.

**Next phase**
- Authentication and accounts implementation.

## Phase 4 — Authentication and Accounts

**Status:** Complete

**Implemented**
- Public student and company registration.
- Email-based login and logout.
- Role-based dashboard redirection.
- Student, company, and teacher profile create/edit views.
- Account details and password change views.
- Django password reset workflow.
- Server-side role authorization and cross-role view rejection.
- Administrator activation/deactivation actions.
- Pending company verification state.
- PDF CV validation for student uploads.

**Validation**
- Full Django test suite passed.
- Registration, login, logout, role redirection, profile management,
  inactive accounts, password reset, and unauthorized role access are covered.

## Phase 2 — Software Design

**Status:** Complete

**Completed work**
- Added a modular server-rendered Django architecture document.
- Documented authentication, authorization, transactions, file security, and
  deployment boundaries.
- Designed the normalized database entities, cardinality, constraints, indexes,
  and integrity rules.
- Added Mermaid UML use-case, class, ER, sequence, and activity diagrams.
- Documented application status transitions and accepted-position capacity.

**Phase 2 artifacts**
- `docs/architecture.md`
- `docs/database-design.md`
- `docs/uml/use-case-diagram.md`
- `docs/uml/class-diagram.md`
- `docs/uml/application-sequence-diagram.md`
- `docs/uml/application-processing-activity-diagram.md`

**Validation**
- Documentation structure was inspected.
- Mermaid blocks were standardized to supported diagram types.
- No executable Django code exists at this milestone, so application tests are
  not applicable.

**Next phase**
- Project initialization and Django scaffolding.
