# Application Processing Activity Diagram

## Mermaid Activity Diagram

```mermaid
flowchart TD
    Start([Application submitted]) --> Auth{Authenticated student?}
    Auth -- No --> Denied[Reject request]
    Auth -- Yes --> Profile{Student profile exists?}
    Profile -- No --> ProfileError[Require profile completion]
    Profile -- Yes --> Lock[Lock offer and application state]
    Lock --> Active{Offer active and verified company?}
    Active -- No --> Closed[Reject unavailable application]
    Active -- Yes --> Deadline{Deadline not passed?}
    Deadline -- No --> Closed
    Deadline -- Yes --> Positions{Positions remain?}
    Positions -- No --> Closed
    Positions -- Yes --> Duplicate{Duplicate application?}
    Duplicate -- Yes --> DuplicateError[Reject duplicate]
    Duplicate -- No --> Documents{Documents valid?}
    Documents -- No --> ValidationError[Display validation errors]
    Documents -- Yes --> Create[Create Pending application]
    Create --> NotifySubmit[Notify company]
    NotifySubmit --> Review[Company sets Under Review]
    Review --> Decision{Decision?}
    Decision -->|Accept| Capacity{Capacity available?}
    Capacity -- No --> RejectCapacity[Reject acceptance]
    Capacity -- Yes --> Accept[Set Accepted]
    Accept --> CreateInternship[Create Internship record]
    CreateInternship --> NotifyAccept[Notify student]
    Decision -->|Reject| Reject[Set Rejected]
    Reject --> NotifyReject[Notify student]
    Decision -->|Withdraw| StudentWithdraw{Pending or Under Review?}
    StudentWithdraw -- Yes --> Withdrawn[Set Withdrawn]
    Withdrawn --> NotifyWithdraw[Notify company]
    StudentWithdraw -- No --> RejectWithdraw[Prevent withdrawal]
    NotifyAccept --> End([Completed])
    NotifyReject --> End
    NotifyWithdraw --> End
    Denied --> End
    ProfileError --> End
    Closed --> End
    DuplicateError --> End
    ValidationError --> End
    RejectCapacity --> End
    RejectWithdraw --> End
```

## Status Transition Rules

| Current | Allowed Next |
|---|---|
| Pending | Under Review, Withdrawn, Rejected |
| Under Review | Accepted, Rejected, Withdrawn |
| Accepted | No normal regression |
| Rejected | No normal student/company transition |
| Withdrawn | No normal reactivation |

Administrators may perform exceptional moderation only through an audited
workflow.

