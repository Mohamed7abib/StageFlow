# Student Internship Application Sequence

## Mermaid Sequence Diagram

```mermaid
sequenceDiagram
    actor Student
    participant Browser
    participant DjangoView
    participant ApplicationForm
    participant Database
    participant Notification
    participant Company

    Student->>Browser: Open offer and submit application
    Browser->>DjangoView: POST application data and documents
    DjangoView->>DjangoView: Require login and student role
    DjangoView->>Database: Select offer and lock transaction
    Database-->>DjangoView: Offer, company, positions, deadline

    alt Offer unavailable or deadline passed
        DjangoView-->>Browser: Validation error
        Browser-->>Student: Show unavailable message
    else Student already applied
        DjangoView->>Database: Check unique student/offer pair
        Database-->>DjangoView: Existing application
        DjangoView-->>Browser: Duplicate application error
        Browser-->>Student: Show duplicate warning
    else Valid application
        DjangoView->>ApplicationForm: Validate fields and PDFs
        ApplicationForm-->>DjangoView: Clean data
        DjangoView->>Database: Create Pending application
        DjangoView->>Database: Create uploaded documents
        DjangoView->>Notification: Create company application notification
        Notification-->>DjangoView: Saved
        Database-->>DjangoView: Commit transaction
        DjangoView-->>Browser: Success redirect
        Browser-->>Student: Show Pending status
        Notification-->>Company: New application notification
    end
```

## Security and Integrity Points

- The Django view verifies authentication and student role.
- The offer and application queries run in a transaction.
- The same server operation checks deadline, active state, duplicate application,
  verification, and position availability.
- The database unique constraint provides an independent duplicate safeguard.
- Notifications are created only after the application transaction succeeds.

