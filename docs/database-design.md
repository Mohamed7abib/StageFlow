# StageFlow — Database Design

## 1. Design Summary

The database is normalized to an application-oriented relational design.
Authentication and role identity live in `accounts.User`. Role profiles live
in dedicated one-to-one models. Business entities are separated by responsibility
and related through foreign keys.

## 2. Core Entities

### `accounts.User`

The custom Django user is the single authentication identity.

| Field | Purpose |
|---|---|
| `id` | Primary key |
| `email` | Unique login identifier |
| `role` | Student, company, teacher, or administrator |
| `is_active` | Allows account deactivation |
| `created_at`, `updated_at` | Audit timestamps |

Email is recommended as `USERNAME_FIELD`; Django's `password` and permission
fields remain available for secure authentication and staff integrations.

### `accounts.Department`

Centralizes university departments and avoids duplicated department strings.

Fields: name, code, description, created_at, updated_at.

### Student domain

`StudentProfile` is a one-to-one profile for a student user. It stores university,
department, specialization, academic year, skills, professional summary,
telephone, and PDF CV. A student user with no profile is handled by profile
creation rather than repeated nullable role records.

### Company domain

`CompanyProfile` is a one-to-one profile for a company user. It stores name,
industry, description, location, website, contact information, registration
documents, and verification state. Verification is maintained separately from
authentication so inactive accounts and unverified companies remain distinct.
Administrator verification decisions notify the company account.

### Teacher domain

`TeacherProfile` is a one-to-one profile for a teacher user. It stores employee
number, department, specialization, telephone, and office information.

### Internship domain

`InternshipOffer` belongs to a company and optionally references a department.
It stores title, description, requirements, domain, location, internship type,
start/end dates, application deadline, positions, and active state.

Indexes cover active/deadline and company/domain/location search patterns.

### Application domain

`InternshipApplication` belongs to one student and one offer. The database
creates a unique constraint on `(student, offer)`, enforcing one application
per offer. It stores status, cover message, submitted/updated timestamps,
and withdrawal status. Valid transitions are enforced in view/model workflows.

`ApplicationDocument` belongs to an application and stores document title,
private file, document type, and upload timestamp.

### Supervision domain

`Internship` connects an accepted application and student to the internship
period, lifecycle state, and 0–100 progress value.

`SupervisionAssignment` assigns a teacher to a student/internship. A unique constraint prevents the same teacher from being assigned twice to the
same internship. It stores assignment status, notes, and timestamps.

`InternshipReport` belongs to an internship, stores title, private report file,
optional textual summary, status, feedback, and review timestamp.
Report uploads use the shared PDF signature, MIME, extension, and 5 MB
validation and are accessible only to the report's student and active assigned
teachers.

`Evaluation` belongs to an internship and records a structured score,
strengths, improvements, comments, evaluator, and completion timestamp.
Each teacher can create at most one evaluation per internship; scores are
validated between 0 and 100.

### Notification and audit domains

`Notification` stores recipient, title, message, read state, timestamps, and
optional generic relation metadata. The generic relation is used for offer,
application, report, and company-related notifications without forcing nullable
foreign keys.

`ActivityLog` stores actor, action, human-readable description, remote IP
address, user-agent, and creation timestamp. The request middleware records
successful authenticated write requests without storing submitted form
content. Entries are immutable through Django administration.

## 3. Entity Relationship Overview

```mermaid
erDiagram
    USER ||--o| STUDENT_PROFILE : has
    USER ||--o| COMPANY_PROFILE : has
    USER ||--o| TEACHER_PROFILE : has
    DEPARTMENT ||--o{ STUDENT_PROFILE : groups
    DEPARTMENT ||--o{ TEACHER_PROFILE : employs
    USER ||--o{ COMPANY_PROFILE : owns
    COMPANY_PROFILE ||--o{ INTERNSHIP_OFFER : publishes
    DEPARTMENT ||--o{ INTERNSHIP_OFFER : targets
    STUDENT_PROFILE ||--o{ INTERNSHIP_APPLICATION : submits
    INTERNSHIP_OFFER ||--o{ INTERNSHIP_APPLICATION : receives
    INTERNSHIP_APPLICATION ||--o{ APPLICATION_DOCUMENT : contains
    INTERNSHIP_APPLICATION ||--o| INTERNSHIP : creates
    INTERNSHIP ||--o{ SUPERVISION_ASSIGNMENT : has
    TEACHER_PROFILE ||--o{ SUPERVISION_ASSIGNMENT : receives
    INTERNSHIP ||--o{ INTERNSHIP_REPORT : receives
    INTERNSHIP ||--o{ EVALUATION : receives
    USER ||--o{ NOTIFICATION : receives
    USER ||--o{ ACTIVITY_LOG : performs
```

## 4. Relationships and Cardinality

- `User` to role profile: optional one-to-one.
- `Department` to `StudentProfile`: many-to-zero-or-one.
- `CompanyProfile` to `InternshipOffer`: one-to-many.
- `InternshipOffer` to `InternshipApplication`: one-to-many.
- `StudentProfile` to `InternshipApplication`: one-to-many.
- `InternshipApplication` to `ApplicationDocument`: one-to-many.
- `InternshipApplication` to `Internship`: optional one-to-one.
- `Internship` to `InternshipReport`: one-to-many.
- `Internship` to `Evaluation`: one-to-many, with application-level uniqueness
  constraints where the final evaluation is single.
- `TeacherProfile` and `Internship`: many-to-many through
  `SupervisionAssignment`.
- `User` to `Notification`: one-to-many.
- `User` to `ActivityLog`: one-to-many.

## 5. Integrity and Validation

- Primary keys use Django's bigint or integer primary key.
- Foreign keys use `PROTECT` for parent records that must remain auditable and
  `CASCADE` for child records owned by a parent.
- `UniqueConstraint(student, offer)` prevents duplicate applications.
- `UniqueConstraint(internship, teacher)` prevents duplicate supervision assignments.
- `UniqueConstraint(internship, evaluator)` prevents duplicate teacher evaluations.
- `CheckConstraint` values such as positive positions and accepted-not-exceeding
  positions may be added where supported.
- `db_index=True` or composite indexes improve search and dashboard queries.
- Application status transitions are revalidated before and after database
  locking.
- Unique email and department code constraints prevent identity ambiguity.
- `created_at` uses auto timestamps; `updated_at` updates on save.

## 6. Application Capacity Rule

Available positions are logically protected as:

```text
accepted_candidate_count < offer.available_positions
```

An acceptance transaction locks the offer/application and rechecks this rule.
The database constraint prevents a negative or invalid position count. If
capacity is exhausted, no further acceptance is possible.

## 7. PostgreSQL and SQLite Compatibility

Models use portable Django field types and constraints. PostgreSQL is the target
production database. SQLite is used for rapid local setup and tests. Generic
relations and JSON fields, if used, must remain portable or be isolated behind
explicit JSONField/SQLite-compatible behavior.

