# StageFlow — Requirements Analysis

## 1. Purpose

StageFlow is a web-based internship and final-year-project (PFE) management
information system for a university ecosystem. It centralizes profiles,
internship opportunities, applications, supervision, reports, evaluations,
notifications, and administration.

The specification is implemented with Python, Django, the Django ORM and
authentication system, Django templates, Bootstrap 5, Bootstrap Icons,
JavaScript, Chart.js, SQLite in local development, and PostgreSQL in production.

## 2. Actors

### 2.1 Student
- Registers and authenticates.
- Maintains academic and professional profile information.
- Uploads a PDF CV.
- Searches and filters approved internship offers.
- Applies, uploads supporting documents, tracks, and withdraws applications.
- Views assigned supervisors, reports, feedback, and evaluations.

### 2.2 Company
- Registers and maintains a company profile.
- Requests verification and provides required company information.
- Creates and manages internship offers.
- Reviews candidates and manages applications.
- Downloads authorized CV and application documents.
- Views recruitment activity and statistics.

### 2.3 Teacher / Supervisor
- Views assigned students and academic profiles.
- Monitors active internships and submitted reports.
- Adds feedback and approves or requests corrections.
- Completes structured student evaluations.
- Reviews student internship history and progress.

### 2.4 Administrator
- Manages users and account activation.
- Verifies or rejects company registrations.
- Moderates offers and applications.
- Assigns supervisors to students.
- Manages departments and academic information.
- Views global dashboards, activity logs, and platform settings.

### 2.5 External and System Actors
- Email or notification delivery service may receive system events.
- Database and file-storage services persist application data and private files.
- The system creates audit/activity records for important actions.

## 3. Functional Requirements

### FR-1 Authentication and Accounts

| ID | Requirement | Priority |
|---|---|---|
| FR-1.1 | The system provides registration, login, logout, and role-based redirection. | Must |
| FR-1.2 | Users have exactly one of: student, company, teacher, or administrator role. | Must |
| FR-1.3 | Inactive accounts cannot authenticate or perform protected operations. | Must |
| FR-1.4 | Users may view and update account settings and authorized profile data. | Must |
| FR-1.5 | Protected views enforce role and object ownership server-side. | Must |

### FR-2 Student Module

| ID | Requirement | Priority |
|---|---|---|
| FR-2.1 | A student can maintain university, department, specialization, academic year, skills, and professional information. | Must |
| FR-2.2 | A student can upload, replace, and remove a PDF CV subject to file validation. | Must |
| FR-2.3 | A student can browse active offers and filter by company, domain, location, and internship type. | Must |
| FR-2.4 | A student can view offer details and available positions. | Must |
| FR-2.5 | A student can submit an application and supporting documents. | Must |
| FR-2.6 | A student can track and withdraw an application when permitted. | Must |
| FR-2.7 | A student can view application history and receive supervisor feedback. | Must |
| FR-2.8 | A student dashboard shows live application and notification statistics. | Must |

### FR-3 Company Module

| ID | Requirement | Priority |
|---|---|---|
| FR-3.1 | A company can maintain its public and verification profile. | Must |
| FR-3.2 | Only verified companies can publish or reactivate internship offers. | Must |
| FR-3.3 | A company can create, edit, and deactivate its own offers. | Must |
| FR-3.4 | A company can define requirements, positions, domain, location, type, deadline, and description. | Must |
| FR-3.5 | A company can view applications only for its own offers. | Must |
| FR-3.6 | A company can view candidate profiles and download authorized documents. | Must |
| FR-3.7 | A company can accept or reject candidates through validated transitions. | Must |
| FR-3.8 | A company dashboard shows live offer and recruitment statistics. | Must |

### FR-4 Teacher and Supervision Module

| ID | Requirement | Priority |
|---|---|---|
| FR-4.1 | Administrators can assign a teacher to a student/internship. | Must |
| FR-4.2 | Teachers can view only assigned student and internship information. | Must |
| FR-4.3 | Teachers can monitor internship progress and history. | Must |
| FR-4.4 | Teachers can review reports and approve or request corrections. | Must |
| FR-4.5 | Teachers can add feedback and complete structured evaluations. | Must |
| FR-4.6 | A teacher dashboard shows live assignment, report, and evaluation status. | Must |

### FR-5 Administration

| ID | Requirement | Priority |
|---|---|---|
| FR-5.1 | Administrators can list, activate, deactivate, and inspect all users. | Must |
| FR-5.2 | Administrators can verify or reject company profiles. | Must |
| FR-5.3 | Administrators can moderate offers and applications. | Must |
| FR-5.4 | Administrators can manage departments and academic information. | Must |
| FR-5.5 | Administrators can view live global analytics and recent activity. | Must |
| FR-5.6 | Administrative actions produce activity-log records. | Must |

### FR-6 Internships and Applications

| ID | Requirement | Priority |
|---|---|---|
| FR-6.1 | Application statuses are Pending, Under Review, Accepted, Rejected, and Withdrawn. | Must |
| FR-6.2 | A student cannot submit multiple applications to one offer. | Must |
| FR-6.3 | Applications close after the offer deadline. | Must |
| FR-6.4 | Applications close when all available positions are filled. | Must |
| FR-6.5 | Status transitions are validated server-side. | Must |
| FR-6.6 | Important status changes create internal notifications. | Must |
| FR-6.7 | Critical application operations use database transactions and constraints. | Must |

### FR-7 Notifications

| ID | Requirement | Priority |
|---|---|---|
| FR-7.1 | Notifications have title, message, recipient, creation time, and read state. | Must |
| FR-7.2 | Notifications may relate to an offer, application, report, or company profile. | Must |
| FR-7.3 | Users have a notification history with read/unread filtering. | Must |
| FR-7.4 | Users can mark notifications as read or unread. | Must |
| FR-7.5 | Application, verification, feedback, and report events generate notifications. | Must |

## 4. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-1 | The UI is responsive on desktop, tablet, and mobile. |
| NFR-2 | Bootstrap 5 and project CSS provide consistent SaaS-style components. |
| NFR-3 | Django password hashing, CSRF protection, session authentication, and server-side authorization are mandatory. |
| NFR-4 | Sensitive files are stored outside public static assets and are served only after authorization. |
| NFR-5 | PDF CV and designated document uploads are restricted by MIME/type and extension checks and a configured maximum size. |
| NFR-6 | Secrets, database credentials, local databases, virtual environments, uploads, and `.env` files are excluded from Git. |
| NFR-7 | Production settings enforce HTTPS and secure cookies/headers appropriate to deployment. |
| NFR-8 | Database constraints, foreign keys, unique constraints, and indexes preserve data integrity. |
| NFR-9 | Dashboard and report values are calculated from database records, never hardcoded. |
| NFR-10 | The codebase follows Django conventions and separates responsibilities among modular applications. |
| NFR-11 | Major workflows and role permissions are covered by Django automated tests. |
| NFR-12 | Database migrations are version-controlled and reversible where practical. |

## 5. Business Rules

1. One user account represents one role.
2. Registration does not automatically grant company publishing rights.
3. An unverified company cannot create or reactivate an active offer.
4. A student cannot apply to the same offer more than once.
5. An offer with a past deadline cannot receive applications.
6. An offer cannot receive applications once all positions are filled.
7. Only the offer owner company or an administrator may moderate an application.
8. Accepted candidates count toward available position capacity.
9. A student may normally withdraw only Pending or Under Review applications.
10. Accepted applications cannot be changed back to Pending.
11. Rejected applications remain terminal in the current workflow; administrators
   use the same validated transition rules and cannot bypass that state.
12. Status changes, report decisions, and company verification create notifications.
13. A teacher may act only on assigned students/internships.
14. Private documents are never accessible through a guessed URL.
15. Administrative actions and security-sensitive changes create activity logs.

## 6. Proposed Django Architecture

| Application | Responsibility |
|---|---|
| `accounts` | Custom user model, role authorization, registration/login/logout, account settings |
| `students` | Student profile, CV, academic information, student dashboard |
| `companies` | Company profile, verification state, company dashboard |
| `internships` | Department, internship offers, offer search/filtering |
| `applications` | Applications, documents, status workflow, application history |
| `supervision` | Teacher profile, supervision assignment, internships, reports, evaluations |
| `notifications` | Internal notification model, history, read state |
| `core` | Shared layouts, activity logging, dashboard helpers, settings-independent utilities |

### Shared Design Decisions

- A custom `User` model will be introduced at project initialization.
- Role-specific models use a one-to-one relationship with `User`.
- Department and academic data are centralized and reusable.
- Views use Django class-based views where reuse improves maintainability and
  function-based views where workflow clarity is stronger.
- Server-side permission mixins/decorators are the sole authorization mechanism.
- Upload validation is implemented both in model/form validation and storage
  configuration.
- Dashboard values are aggregated with Django ORM queries.
- Chart.js consumes server-generated JSON/structured template context.

## 7. Main Use Cases

1. Student registers and completes a profile.
2. Student uploads a CV and applies to an offer.
3. Company verifies, publishes offers, and manages candidates.
4. Company accepts or rejects an applicant.
5. Administrator verifies the company and assigns a supervisor.
6. Teacher reviews reports and submits feedback/evaluation.
7. Student tracks application and internship progress.
8. Administrator monitors users, applications, and system activity.
9. Recipient receives and reads internal notifications.

## 8. Acceptance Criteria for Phase 1

- Requirements are traceable by requirement identifiers.
- Every actor and role permission is identified.
- Functional and non-functional requirements are separated.
- Business and workflow rules are explicit.
- Database and application responsibilities are proposed.
- The initial architecture is ready for UML and database design in Phase 2.

