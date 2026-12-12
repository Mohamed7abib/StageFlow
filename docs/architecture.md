# StageFlow — Software Architecture

## 1. Architectural Style

StageFlow uses a modular server-rendered Django architecture. It keeps
domain responsibilities separated while avoiding the operational complexity
of a distributed service architecture.

The browser requests an HTTP page or form action. Django resolves the URL,
applies authentication and role authorization, validates forms, executes
domain logic through the ORM, and renders an HTML template. Chart.js receives
server-calculated JSON values through template context or dedicated data views.

## 2. Django Application Responsibilities

| Application | Responsibility |
|---|---|
| `accounts` | Custom user, roles, registration, login, logout, account settings |
| `students` | Student profile, academic information, CV, student dashboard |
| `companies` | Company profile, verification, company dashboard |
| `internships` | Department and internship offer data, search and filtering |
| `applications` | Applications, document uploads, status workflow |
| `supervision` | Teacher profiles, assignments, reports, evaluations |
| `notifications` | Notification persistence, unread state, notification history |
| `core` | Activity logs, shared mixins, template utilities, project-level views |

## 3. Layered Request Flow

```text
Browser
  -> Django URL routing
  -> Authentication middleware
  -> Role/object authorization mixin or decorator
  -> Form validation
  -> View/service workflow
  -> Django ORM transaction
  -> PostgreSQL or SQLite
  -> Django template response
  -> Bootstrap/JavaScript/Chart.js
```

### Why this structure

- Django templates match the required stack and keep server-side authorization
  directly adjacent to rendered controls.
- Custom authorization mixins prevent role and object checks from being copied
  into every view.
- Thin views delegate integrity-sensitive operations to model/form/service
  methods.
- A modular application layout separates domain concerns and keeps migrations
  understandable.

## 4. Authentication and Authorization

A custom `User` model stores authentication data and the role. Role-specific
data is stored in one-to-one profile models. This avoids four separate login
systems and permits Django's session authentication to remain the authority.

Authorization must be enforced at the view/query level:

- Django login decorators/mixins reject anonymous users.
- Role mixins allow only the expected role.
- Object queries include ownership constraints.
- Company application views filter by `offer__company__user=request.user`.
- Teacher views filter assignments by `teacher__user=request.user`.
- Student views filter by `student__user=request.user`.
- Notification history and read-state actions filter by `recipient=request.user`.
- File download views recheck authorization before opening private storage.
- Administrators receive explicit elevated permissions.

Hiding buttons in templates is only UX; every protected endpoint also checks role
and ownership.

## 5. Data and File Architecture

Local development uses SQLite. Production uses PostgreSQL through environment
configuration. The ORM and migrations keep application code independent of the
database engine.

Private uploads use Django `FileField` or `ImageField` only after server-side
validation. Sensitive files are excluded from source control and stored outside
static assets. Production may replace local media storage with private object
storage after adding Django storage configuration.

## 6. Transaction Boundaries

The application creates database transactions around:

- application submission;
- application status changes;
- accepted position capacity updates;
- withdrawal operations;
- company verification decisions;
- report approval decisions;
- notification creation paired with state changes.

Transactions use `select_for_update()` where concurrent writes can make the
result unsafe. Database constraints provide the final integrity boundary.
Supervision assignments are managed through Django admin and are protected by
a unique internship/teacher database constraint.
Notification read-state changes use recipient-scoped POST actions; the global
unread badge is derived from the current user's notification records.

## 7. Separation of Concerns

### Models
Own fields, relationships, database constraints, basic model invariants, and
cross-object helper methods.

### Forms
Own HTML input validation, user-facing field errors, and file validation.

### Views
Resolve an authenticated request, perform authorization, call form/model logic,
and select a template or download response.

### Templates
Present server-provided data and controls. They contain no authorization
authority and no dashboard statistics calculation.

### Tests
Exercise views and workflows through Django's test client and ORM, including
unauthorized access and file handling.

## 8. Security Controls

- Django password hashing and configurable password validation.
- CSRF protection on state-changing POST requests.
- Session cookies and production secure-cookie settings.
- Role and object authorization on every protected view.
- File extension, MIME, and size validation.
- Parameterized ORM queries.
- Environment-based secret and database configuration.
- Audit records for administrative and status-changing actions.
- Activity middleware records successful authenticated write routes without
  storing request bodies; activity records are read-only in Django admin.
- PDF/private-document download endpoints that test authorization.

## 9. Scalability and Deployment

The deployment unit is a Waitress WSGI process behind a trusted TLS reverse
proxy, with PostgreSQL and a private persistent media volume. Stateless
sessions may use a database-backed or Redis-backed session store in production.
Static files use a collectstatic deployment process and are served separately
from private uploads. See the [deployment guide](deployment.md) for required
environment variables and release steps.
The modular boundaries allow later extraction of notification delivery or
document processing but do not require microservices.

