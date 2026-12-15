# YouTrack: readiness-stage tasks

Project: https://cuhakc.youtrack.cloud/projects/DIP (key `DIP`, Kanban board).

## Team in the tracker

| YouTrack login | Full name to show | Role |
|----------------|-------------------|------|
| `admin` | Sultan Agibaev | Backend, DevOps, project admin |
| `thefraze2007` | Arman Myrzakeldy Uly | AI / ML module |
| `240733` | Almukhammed | Mobile app, UX |

Set the full name in **Administration → Users → (user) → Full name**, or let the script below do it.

## Tasks

`DIP-tasks-readiness.csv` contains 22 tasks (DIP-14 … DIP-35): summary, description with *Result / Definition of done / Evidence / Owner*, assignee login, priority, due date and state. The `Issue Id` column is the ID used in branch names and commit messages; YouTrack assigns the real ID on creation (they match if the project currently ends at DIP-13 and the tasks are created in file order).

### Option A — script (recommended)

1. In YouTrack: avatar → **Profile → Account Security → New token** (scopes: YouTrack, Hub). Copy it.
2. Run from the repository root:

```bash
export YOUTRACK_URL=https://cuhakc.youtrack.cloud
export YOUTRACK_TOKEN=perm:xxxx          # never commit the token
python docs/youtrack/import_to_youtrack.py --dry-run
python docs/youtrack/import_to_youtrack.py
```

The script sets the three full names, creates the issues in file order, sets Assignee, Priority, Due Date and State (mapped to the project's state names, e.g. Done/Fixed, Open/Submitted) and skips summaries that already exist. Revoke the token afterwards.

### Option B — manual

Create each row as an issue in DIP (Summary, Description, Assignee, Priority, Due date, State). Then on the Kanban board move "Done" tasks to the done column and attach the branch / commit links from the *Evidence* line.
