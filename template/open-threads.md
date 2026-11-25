# Open threads

Every piece of work that is in progress, paused or waiting on someone. **One read answers "where were we".**
Each row points to the file with the full state; this file holds only status, owner, date and next step.

Rules: add a row when work is paused or handed off, and update `Last touched` whenever its resume point changes.
When it's done, move the row to "Closed recently" (and drop it from there after about a month). The health check flags rows untouched for 14+ days.

| Thread | Status | Owner / waiting on | Last touched | Next step | Full state |
|---|---|---|---|---|---|

## Parked — kept on purpose

The user parked these deliberately, so the health check doesn't age-check them. Move a row back up when work resumes.

| Thread | Status | Owner / waiting on | Last touched | Next step | Full state |
|---|---|---|---|---|---|

## Closed recently

| Thread | Closed | Where |
|---|---|---|
