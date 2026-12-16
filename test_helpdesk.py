import json
import pytest
from helpdesk import Tracker, main


@pytest.fixture
def tracker(tmp_path):
    return Tracker(tmp_path / 'tickets.json')


def test_create(tracker):
    ticket = tracker.create('  Wi-Fi failure  ', 'high')
    assert (ticket['id'], ticket['title'], ticket['priority'], ticket['status']) == (1, 'Wi-Fi failure', 'High', 'Open')
    assert ticket['created_at'] and ticket['updated_at']


def test_empty_title(tracker):
    with pytest.raises(ValueError, match='Please enter an issue'):
        tracker.create('  ', 'Low')
    assert not tracker.path.exists()


def test_invalid_priority(tracker):
    with pytest.raises(ValueError):
        tracker.create('Wi-Fi', 'unknown')
    assert tracker.search() == []


def test_persistence_and_ids(tracker):
    first = tracker.create('Wi-Fi', 'High')
    reopened = Tracker(tracker.path)
    assert reopened.get(1) == first
    assert reopened.create('Printer', 'Low')['id'] == 2
    assert len(Tracker(tracker.path).search()) == 2


def test_search_and_filters(tracker):
    tracker.create('Wi-Fi failure', 'High')
    tracker.create('Printer failure', 'Low')
    tracker.update(1, status='In Progress')
    assert [t['id'] for t in tracker.search('FAILURE', 'in progress', 'high')] == [1]
    assert tracker.search('missing') == []


def test_update_and_close(tracker):
    tracker.create('Wi-Fi', 'High')
    tracker.update(1, status='In Progress', priority='Urgent')
    tracker.update(1, status='Resolved', resolution='Reconnected Wi-Fi')
    ticket = tracker.update(1, status='Closed')
    assert ticket['status'] == 'Closed'
    assert ticket['priority'] == 'Urgent'
    assert Tracker(tracker.path).get(1) == ticket
    assert tracker.search('reconnected') == [ticket]


def test_close_requires_note(tracker):
    tracker.create('Wi-Fi', 'Low')
    with pytest.raises(ValueError, match='resolution note'):
        tracker.update(1, status='Closed')
    assert tracker.get(1)['status'] == 'Open'


def test_invalid_status(tracker):
    tracker.create('Wi-Fi', 'Low')
    with pytest.raises(ValueError):
        tracker.update(1, status='unknown')
    assert tracker.get(1)['status'] == 'Open'


def test_missing_ticket(tracker):
    with pytest.raises(ValueError, match='Ticket not found'):
        tracker.update(99, status='Open')


@pytest.mark.parametrize('content', ['not JSON', '{}', '[{}]'])
def test_bad_file_is_preserved(tmp_path, content):
    path = tmp_path / 'tickets.json'
    path.write_text(content)
    with pytest.raises(ValueError):
        Tracker(path)
    assert path.read_text() == content


def test_cli(tmp_path, monkeypatch, capsys):
    answers = iter(['1', ' ', '1', 'Wi-Fi', 'High', '2', '3', 'wi-fi', '', '',
                    '4', '1', 'In Progress', 'Urgent', '', '5', '1', 'Reconnected', '6'])
    monkeypatch.setattr('builtins.input', lambda _: next(answers))
    path = tmp_path / 'tickets.json'
    assert main(path) == 0
    output = capsys.readouterr().out
    assert 'Please enter an issue.' in output
    assert 'Ticket created:' in output
    assert 'Closed' in output
    assert json.loads(path.read_text())[0]['resolution'] == 'Reconnected'
