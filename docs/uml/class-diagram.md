# Class Diagram

## Mermaid Diagram

```mermaid
classDiagram
    class User {
        +BigAutoField id
        +String email
        +String role
        +Boolean isActive
        +register()
        +authenticate()
    }

    class StudentProfile {
        +University university
        +Department department
        +String specialization
        +String academicYear
        +String skills
        +File cv
    }

    class CompanyProfile {
        +String name
        +String industry
        +String location
        +String verificationStatus
        +requestVerification()
    }

    class TeacherProfile {
        +Department department
        +String employeeNumber
        +String specialization
    }

    class Department {
        +String name
        +String code
    }

    class InternshipOffer {
        +String title
        +String domain
        +String location
        +String offerType
        +Date deadline
        +Integer availablePositions
        +Boolean isActive
        +canReceiveApplications()
    }

    class InternshipApplication {
        +String status
        +String coverMessage
        +submit()
        +changeStatus()
        +withdraw()
    }

    class ApplicationDocument {
        +String title
        +String documentType
        +File file
    }

    class Internship {
        +Date startDate
        +Date endDate
        +String status
        +Integer progress
    }

    class SupervisionAssignment {
        +Date assignedAt
        +Boolean isActive
    }

    class InternshipReport {
        +String title
        +Text summary
        +File file
        +String status
        +String feedback
        +DateTime submittedAt
        +DateTime reviewedAt
    }

    class Evaluation {
        +Decimal score
        +Text strengths
        +Text improvements
        +Text comments
        +DateTime completedAt
    }

    class Notification {
        +String title
        +Text message
        +Boolean isRead
        +markRead()
    }

    class ActivityLog {
        +String action
        +Text description
        +IPAddress ipAddress
        +String userAgent
        +DateTime createdAt
    }

    User "1" -- "0..1" StudentProfile
    User "1" -- "0..1" CompanyProfile
    User "1" -- "0..1" TeacherProfile
    Department "1" -- "*" StudentProfile
    Department "1" -- "*" TeacherProfile
    CompanyProfile "1" -- "*" InternshipOffer
    Department "1" -- "*" InternshipOffer
    StudentProfile "1" -- "*" InternshipApplication
    InternshipOffer "1" -- "*" InternshipApplication
    InternshipApplication "1" -- "*" ApplicationDocument
    InternshipApplication "1" -- "0..1" Internship
    Internship "1" -- "*" SupervisionAssignment
    TeacherProfile "1" -- "*" SupervisionAssignment
    Internship "1" -- "*" InternshipReport
    Internship "1" -- "*" Evaluation
    TeacherProfile "1" -- "*" Evaluation
    User "1" -- "*" Notification
    User "1" -- "*" ActivityLog
```

## Technical Relationships

Role profiles use one-to-one relationships with `User`. The
`SupervisionAssignment` model is an association entity because assignment data
and lifecycle status are needed in addition to the teacher/internship pair.
The application is unique per student and offer through a database constraint.

