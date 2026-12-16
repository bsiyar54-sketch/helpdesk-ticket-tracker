"""A small, local command-line helpdesk ticket tracker."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

PRIORITIES = ('Low', 'Medium', 'High', 'Urgent')
STATUSES = ('Open', 'In Progress', 'Resolved', 'Closed')
DEFAULT_FILE = Path(__file__).resolve().with_name('tickets.json')


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def choice(value, allowed):
    for item in allowed:
        if value.strip().casefold() == item.casefold():
            return item
    raise ValueError(f"Choose one of: {', '.join(allowed)}.")


class Tracker:
    def __init__(self, path=DEFAULT_FILE):
        self.path = Path(path)
        self.tickets = []
        if self.path.exists():
            self.tickets = json.loads(self.path.read_text(encoding='utf-8'))
            required = {'id', 'title', 'priority', 'status', 'created_at', 'updated_at', 'resolution'}
            if not isinstance(self.tickets, list) or any(
                not isinstance(t, dict) or not required.issubset(t)
                or type(t['id']) is not int or t['id'] < 1
                or any(not isinstance(t[k], str) for k in required - {'id'})
                or not t['title'].strip() or t['priority'] not in PRIORITIES
                or t['status'] not in STATUSES for t in self.tickets
            ) or len({t['id'] for t in self.tickets}) != len(self.tickets):
                raise ValueError('Invalid ticket file. Existing data has not been changed.')
            for ticket in self.tickets:
                steps = ticket.setdefault('steps', [])
                if not isinstance(steps, list) or any(
                    not isinstance(step, str) or not step.strip() for step in steps
                ):
                    raise ValueError('Invalid troubleshooting history. Existing data has not been changed.')

    def _save(self, tickets):
        # Replace the original only after writing the complete new data.
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(self.path.name + '.tmp')
        temporary.write_text(json.dumps(tickets, indent=2) + '\n', encoding='utf-8')
        temporary.replace(self.path)
        self.tickets = tickets

    def create(self, title, priority):
        title = title.strip()
        if not title:
            raise ValueError('Please enter an issue.')
        priority = choice(priority, PRIORITIES)
        timestamp = now()
        ticket = {'id': max((t['id'] for t in self.tickets), default=0) + 1,
                  'title': title, 'priority': priority, 'status': 'Open',
                  'created_at': timestamp, 'updated_at': timestamp, 'resolution': '', 'steps': []}
        self._save(self.tickets + [ticket])
        return self._copy(ticket)

    @staticmethod
    def _copy(ticket):
        return {**ticket, 'steps': list(ticket['steps'])}

    def add_step(self, ticket_id, note):
        note = note.strip()
        if not note:
            raise ValueError('Enter a troubleshooting step.')
        ticket = self.get(ticket_id)
        if ticket['status'] in ('Resolved', 'Closed'):
            raise ValueError('Reopen the ticket before adding troubleshooting steps.')
        ticket['steps'].append(note)
        ticket['updated_at'] = now()
        self._save([ticket if t['id'] == ticket_id else t for t in self.tickets])
        return self._copy(ticket)

    def get(self, ticket_id):
        for ticket in self.tickets:
            if ticket['id'] == ticket_id:
                return self._copy(ticket)
        raise ValueError('Ticket not found.')

    def search(self, text='', status=None, priority=None):
        status = choice(status, STATUSES) if status else None
        priority = choice(priority, PRIORITIES) if priority else None
        text = text.strip().casefold()
        return [self._copy(t) for t in self.tickets
                if (text in t['title'].casefold() or text in t['resolution'].casefold())
                and (status is None or t['status'] == status)
                and (priority is None or t['priority'] == priority)]

    def update(self, ticket_id, *, status=None, priority=None, resolution=None):
        ticket = self.get(ticket_id)
        if status is not None:
            ticket['status'] = choice(status, STATUSES)
        if priority is not None:
            ticket['priority'] = choice(priority, PRIORITIES)
        if resolution is not None:
            ticket['resolution'] = resolution.strip()
        if ticket['status'] in ('Resolved', 'Closed') and not ticket['resolution']:
            raise ValueError('Enter a resolution note before resolving or closing a ticket.')
        ticket['updated_at'] = now()
        self._save([ticket if t['id'] == ticket_id else t for t in self.tickets])
        return self._copy(ticket)


def show(tickets):
    if not tickets:
        print('No tickets found.')
    for ticket in tickets:
        print(f"#{ticket['id']:03d} | {ticket['priority']} | {ticket['status']} | {ticket['title']}")
        print(f"  Created: {ticket['created_at']} | Updated: {ticket['updated_at']}")
        for number, step in enumerate(ticket['steps'], start=1):
            print(f'  Step {number}: {step}')
        if ticket['resolution']:
            print(f"  Resolution: {ticket['resolution']}")


def main(path=DEFAULT_FILE):
    try:
        tracker = Tracker(path)
    except (OSError, ValueError) as error:
        print(f'Could not load tickets: {error}')
        return 1
    print('Helpdesk Ticket Tracker')
    while True:
        try:
            print('\n1. Create ticket\n2. View all tickets\n3. Search / filter tickets'
                  '\n4. Update ticket\n5. Close ticket\n6. Exit\n7. Add troubleshooting step')
            option = input('Choose an option: ').strip()
            if option == '1':
                # Based on the original starter: collect and validate an issue title.
                title = input('What issue are you reporting? ').strip()
                if not title:
                    print('Please enter an issue.')
                    continue
                priority = input(f"Priority ({'/'.join(PRIORITIES)}): ")
                ticket = tracker.create(title, priority)
                print('Ticket created:')
                show([ticket])
            elif option == '2':
                show(tracker.search())
            elif option == '3':
                text = input('Search title or resolution (blank for all): ')
                status = input(f"Status ({'/'.join(STATUSES)}; blank for all): ").strip()
                priority = input(f"Priority ({'/'.join(PRIORITIES)}; blank for all): ").strip()
                show(tracker.search(text, status or None, priority or None))
            elif option in ('4', '5'):
                ticket_id = int(input('Ticket ID: '))
                current = tracker.get(ticket_id)
                if option == '4':
                    status = input(f"New status ({'/'.join(STATUSES)}; blank to keep): ").strip() or None
                    priority = input(f"New priority ({'/'.join(PRIORITIES)}; blank to keep): ").strip() or None
                else:
                    status, priority = 'Closed', None
                note = input('Resolution note (blank to keep existing): ').strip() or None
                updated = tracker.update(current['id'], status=status, priority=priority, resolution=note)
                print('Ticket updated:')
                show([updated])
            elif option == '7':
                ticket_id = int(input('Ticket ID: '))
                note = input('Troubleshooting step: ')
                print('Step saved:')
                show([tracker.add_step(ticket_id, note)])
            elif option == '6':
                print('Goodbye.')
                return 0
            else:
                print('Choose an option from 1 to 7.')
        except (ValueError, OSError) as error:
            print(f'Error: {error}')
        except (EOFError, KeyboardInterrupt):
            print('\nGoodbye.')
            return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DEFAULT_FILE, help='Path to the JSON ticket file')
    args = parser.parse_args()
    raise SystemExit(main(args.data))
