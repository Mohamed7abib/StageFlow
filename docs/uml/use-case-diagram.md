# Use Case Diagram

## Actors

- Student
- Company
- Teacher/Supervisor
- Administrator
- Notification System

## Mermaid Diagram

```mermaid
flowchart LR
    Student((Student))
    Company((Company))
    Teacher((Teacher))
    Administrator((Administrator))
    NotificationSystem((Notification System))

    subgraph StageFlow
        Authentication[Register and authenticate]
        Profile[Maintain role profile]
        CV[Upload CV]
        Search[Search and filter offers]
        Apply[Apply for internship]
        Track[Track application]

        Verification[Verify company]
        Publish[Publish internship offer]
        ManageOffers[Manage offers]
        ReviewCandidates[Review candidates]
        DecideApplication[Accept or reject application]

        ReviewReports[Review reports]
        Feedback[Add feedback]
        Evaluate[Evaluate student]

        Users[Manage users]
        Departments[Manage departments]
        Assign[Assign teacher]
        Statistics[View global statistics]
        Notifications[Receive notifications]
    end

    Student --> Authentication
    Student --> Profile
    Student --> CV
    Student --> Search
    Student --> Apply
    Student --> Track

    Company --> Authentication
    Company --> Profile
    Company --> Publish
    Company --> ManageOffers
    Company --> ReviewCandidates
    Company --> DecideApplication

    Teacher --> Authentication
    Teacher --> Profile
    Teacher --> ReviewReports
    Teacher --> Feedback
    Teacher --> Evaluate

    Administrator --> Users
    Administrator --> Verification
    Administrator --> Departments
    Administrator --> Assign
    Administrator --> Statistics

    NotificationSystem --> Notifications
    Apply -. includes .-> Notifications
    DecideApplication -. includes .-> Notifications
    Verification -. includes .-> Notifications
    ReviewReports -. includes .-> Notifications
```

## Relationship Explanation

The use cases are grouped by actor responsibilities. Registration and profile
maintenance are shared account-level activities. Company verification is
restricted to administrators. Accept/reject decisions include notifications,
and report decisions notify students.

