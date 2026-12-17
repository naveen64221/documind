# Acme Cloud Team Onboarding Guide (sample document)

## On-call
Engineers join the on-call rotation after 30 days. Each shift lasts one week,
from Monday 10:00 to the next Monday 10:00. Pages must be acknowledged within
15 minutes. Severity 1 incidents require a postmortem within 5 business days.

## Deployments
All services deploy through the CI/CD pipeline. Production deploys are blocked
on Fridays after 14:00 unless the change fixes a Severity 1 incident.
Every deploy needs one approving code review and green tests.

## Access
New engineers get read-only production access in week one. Write access needs
manager approval and completion of the security training course.
