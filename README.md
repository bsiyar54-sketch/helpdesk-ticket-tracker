# Python Helpdesk Ticket Tracker

A beginner-friendly command-line project that models a basic first-line IT support ticket workflow. Rebuilt from a starter exercise that collected and validated an issue title.

## Features

- Create tickets with automatic IDs, priority and UTC timestamps.
- View tickets and search by title or resolution; filter by status and priority.
- Update priorities and statuses, and record resolution notes.
- Resolve or close tickets only when a resolution note exists.
- Save tickets to a local JSON file and reload them on restart.
- Validate user input and protect existing data from malformed-file overwrites.

## Run on Windows

Install Python 3.10 or newer. Extract the ZIP, open Command Prompt in the `helpdesk_tracker` folder, and run:

```cmd
python helpdesk.py
```

If `python` is not recognised on Windows, try `py helpdesk.py`.
The application uses only the Python standard library. The default `tickets.json` is created next to the script when the first ticket is saved. To use a separate practice file:

```cmd
python helpdesk.py --data practice.json
```

## Example workflow

1. Choose **1** to create a ticket. Enter `Wi-Fi connectivity failure` and priority `High`.
2. Choose **2** to view tickets. Note the assigned ticket ID.
3. Choose **4** to update that ticket to `In Progress`.
4. After troubleshooting, choose **4** again to mark it `Resolved` and enter a resolution note, such as `Re-enabled Wi-Fi and verified connectivity`.
5. Choose **5** to close the resolved ticket, keeping its existing note if appropriate.
6. Choose **6** to exit. Run the application again to confirm the ticket was saved.

Priorities: Low, Medium, High, Urgent. Statuses: Open, In Progress, Resolved, Closed. The application permits reopening a ticket through the update menu.

## Automated tests

From the project folder, run:

```cmd
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q
```

Alternatively, if pytest is already installed, run `python -m pytest -q`.

Tests cover ticket creation, validation, persistence and IDs, searching/filtering, updates, closing, missing tickets, malformed JSON/data, and an interactive menu workflow. They use temporary files rather than production ticket data.

## Verification and scope

The rebuilt project was tested in a Linux environment with Python 3.13.5 and pytest 9.0.2 on 16 December 2026: all 13 tests passed. A separate command-line smoke test created, viewed, updated and closed a practice ticket, then confirmed that it was still present on restart. Windows execution has not yet been independently verified.

This is a single-user learning project, not a production service desk platform. It has no authentication, encryption, concurrent-write protection or multi-user support. Use fictional ticket data; do not enter passwords, real customer details or other sensitive information. Do not publish `tickets.json` to GitHub.

## Files

- `helpdesk.py` — application and ticket storage logic
- `test_helpdesk.py` — automated tests
- `requirements-dev.txt` — test dependency
- `.gitignore` — excludes local ticket data, virtual environments and caches
- `VERIFICATION.txt` — captured verification output

Before describing this project on a CV, run it yourself and be prepared to explain how it works and what assistance was used to build it.
