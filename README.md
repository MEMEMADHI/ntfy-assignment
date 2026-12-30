# Gradescope Assignment Reminder

Gradescope doesn't send reminders before assignments are due, so I built a tool that does. It checks my Gradescope account automatically, sends a daily summary of what's due to my phone, and keeps nagging me about anything due soon **until I actually submit it**.

## Features

- **Automatic sync with Gradescope**: pulls every assignment, due date, and submission status for the current semester. No manual entry.
- **Daily summary**: one push notification each day listing everything still due, soonest first.
- **Urgent reminders**: hourly notifications for anything due within 2 days.
- **Stops when you submit**: once Gradescope shows an assignment as submitted, its reminders stop on their own.
- **Runs in the cloud**: works even when my laptop is closed.

## How it works

```
cron-job.org (on-time trigger)
        │
        ▼
GitHub Actions ── runs tracker.py
        │
        ├── logs in to Gradescope (gradescopeapi)
        ├── finds unsubmitted assignments with upcoming due dates
        │
        └──▶ ntfy topic ──▶ push notification on my phone
```

1. **cron-job.org** triggers the GitHub Actions workflow on a fixed schedule (GitHub's own scheduler was often hours late, so I moved the timing to an external trigger).
2. **GitHub Actions** runs `tracker.py` in either `summary` or `nag` mode.
3. The script logs in to Gradescope, filters to the current semester, and skips anything without a due date, already submitted, or past due.
4. It sends the notifications to my phone through **ntfy**.

## Tech stack

| Part | Tool |
|---|---|
| Language | Python 3.12 |
| Gradescope data | [gradescopeapi](https://github.com/nyuoss/gradescope-api) (unofficial) |
| Push notifications | [ntfy](https://github.com/binwiederhier/ntfy) |
| Hosting / runs | GitHub Actions |
| Scheduling | [cron-job.org](https://cron-job.org) → GitHub `workflow_dispatch` API |
| Secrets | `.env` locally, GitHub Actions secrets in the cloud |

## Project structure

```
.
├── .github/workflows/reminders.yml   # GitHub Actions workflow
├── tracker.py                        # main script (summary + nag modes)
├── gs_test.py                        # script I used to explore the Gradescope data
├── .env                              # credentials (not committed)
└── .gitignore
```

## Setup

### 1. Clone and install

```bash
git clone https://github.com/MEMEMADHI/ntfy-assignment.git
cd ntfy-assignment
pip install gradescopeapi python-dotenv requests
```

### 2. Get a Gradescope password

If you normally sign in through your school (SSO), set a direct Gradescope password using **Forgot your password?** on gradescope.com.

### 3. Set up ntfy

Install the ntfy app (iOS or Android) and subscribe to a hard-to-guess topic name. Anyone who knows the topic name can read or send to it.

### 4. Create a `.env` file

```
GS_EMAIL=your_school_email
GS_PASSWORD=your_gradescope_password
NTFY_TOPIC=your-notification-topic
```

`.env` is listed in `.gitignore`, so it is never pushed to GitHub.

### 5. Set the semester

In `tracker.py`, update:

```python
CURRENT_SEMESTER = ("Fall", "2026")
```

### 6. Run it locally

```bash
python tracker.py summary   # daily summary
python tracker.py           # urgent nags (due within 2 days)
```

### 7. Run it in the cloud

1. In the GitHub repo, add the three values from `.env` under **Settings → Secrets and variables → Actions**.
2. Create a fine-grained GitHub token limited to this repo with **Actions: Read and write** permission.
3. On cron-job.org, create two jobs that send a `POST` request to:
   ```
   https://api.github.com/repos/<owner>/<repo>/actions/workflows/reminders.yml/dispatches
   ```
   with headers `Authorization: Bearer <token>`, `Accept: application/vnd.github+json`, `Content-Type: application/json`, and bodies:
   - Daily summary: `{"ref": "main", "inputs": {"mode": "summary"}}`
   - Hourly nags: `{"ref": "main", "inputs": {"mode": "nag"}}`

## What I learned

- Working with a third-party library and reading its data structures to figure out what fields I needed
- Keeping credentials out of source control with `.env`, `.gitignore`, and GitHub secrets
- Running code on a schedule with GitHub Actions, and debugging failed runs from the logs
- Finding out the hard way that GitHub's free scheduler isn't reliable, and fixing it with an external trigger through the GitHub API
- Sending push notifications to a phone with plain HTTP requests

## Limitations

- `gradescopeapi` is unofficial, so changes to Gradescope's website could break it.
- The semester is set by hand in `tracker.py`.

## Future ideas

- Add Canvas assignments with [canvasapi](https://github.com/ucfopen/canvasapi) so every class is in one place
- Detect the current semester automatically
- Move hosting to AWS Lambda with an EventBridge schedule
- Android version with a notification that reappears every time the phone is unlocked
