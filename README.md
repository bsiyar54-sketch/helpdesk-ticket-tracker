# Python Helpdesk Ticket Tracker

A local command-line project for practising first-line IT support. Create a ticket, record what you tried, close it with a resolution and check that it survives a restart.

## Quick demo

Python 3.10 or newer. Running the app requires no extra packages, accounts, API keys or internet access.

    python helpdesk.py --data practice.json

1. Choose **1** to create a fictional Wi-Fi ticket at **High** priority.
2. Choose **7** twice for ticket **1**. Record “Checked Wi-Fi settings” and “Retested connectivity”.
3. Choose **5** to close the ticket and enter a resolution. The tracker refuses to close without a resolution note.
4. Exit and run the same command again. Choose **2** to see both steps and the resolution.

Other options let you search or filter tickets and change priorities and statuses. Older ticket files without a step history still open normally.

## Tests

Run the five history tests without installing anything:

    python -m unittest -v test_step_history

If pytest is already installed, run both suites with `python -m pytest -q`. The history tests check ordering, persistence, invalid inputs, reopening and backward compatibility.

## Limitations

This is a single-user practice tool, not a production helpdesk. It has no authentication, encryption or concurrent-write protection. Use fictional tickets only. Do not commit generated ticket data, local environment files or credentials.
