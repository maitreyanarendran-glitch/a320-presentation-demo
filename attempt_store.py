"""Local SQLite storage for supervised A320 student training assessments.

The Nilai University student ID is the user-provided identifier for grouping
sessions. This tool does NOT verify university enrolment or identity.
Store the .sqlite3 file securely: it contains personally identifiable education data.
"""
from __future__ import annotations
import hashlib
import json
import re
import sqlite3
from contextlib import contextmanager, closing
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / 'a320_results.sqlite3'
STUDENT_ID_RE = re.compile(r'^[A-Za-z0-9_-]{4,24}$')


def normalize_student_id(value: str) -> str:
    """Preserve leading zeros; IDs remain text, never numbers."""
    value = (value or '').strip().upper()
    if not STUDENT_ID_RE.fullmatch(value):
        raise ValueError('Enter your assigned student ID (4-24 letters/digits; hyphen and underscore accepted).')
    return value


def _attempt_key(scenario: str, student: str, started: str) -> str:
    # Student ID is part of the key, so simultaneous students can never collide.
    return hashlib.sha256(f'{scenario}|{student}|{started}'.encode('utf-8')).hexdigest()[:32]


@contextmanager
def _connect(db_path: str | Path | None = None):
    with closing(sqlite3.connect(str(db_path or DB_PATH), timeout=8)) as db:
        db.execute('PRAGMA busy_timeout=8000')
        db.execute('''CREATE TABLE IF NOT EXISTS attempts (
            attempt_id TEXT PRIMARY KEY,
            scenario_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            started_utc TEXT NOT NULL,
            completed_utc TEXT NOT NULL,
            score INTEGER NOT NULL,
            max_score INTEGER NOT NULL,
            score_percent REAL NOT NULL,
            duration_seconds INTEGER NOT NULL,
            mistake_count INTEGER NOT NULL,
            result_json TEXT NOT NULL
        )''')
        db.execute('CREATE INDEX IF NOT EXISTS attempts_student ON attempts(student_id, scenario_id, started_utc)')
        db.execute('''CREATE TABLE IF NOT EXISTS activity_events (
            event_id TEXT PRIMARY KEY,
            attempt_id TEXT NOT NULL,
            scenario_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            started_utc TEXT NOT NULL,
            occurred_utc TEXT NOT NULL,
            event_type TEXT NOT NULL,
            event_json TEXT NOT NULL
        )''')
        db.execute('CREATE INDEX IF NOT EXISTS events_student ON activity_events(student_id, scenario_id, started_utc)')
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise


def _duration(started: str, completed: str) -> int:
    a = datetime.fromisoformat(started.replace('Z', '+00:00'))
    b = datetime.fromisoformat(completed.replace('Z', '+00:00'))
    return max(0, int((b - a).total_seconds()))


def record_event(scenario: str, student_id: str, started: str, occurred: str,
                 event_type: str, details: dict | None = None,
                 db_path: str | Path | None = None) -> bool:
    """Autosave actions even for a session that is never submitted.

    Replaying a Streamlit render with identical details is idempotent.
    """
    student = normalize_student_id(student_id)
    if not scenario or not started or not occurred or not event_type:
        raise ValueError('Incomplete activity event')
    payload = json.dumps(details or {}, sort_keys=True, ensure_ascii=False)
    key = hashlib.sha256(f'{scenario}|{student}|{started}|{occurred}|{event_type}|{payload}'.encode('utf-8')).hexdigest()[:32]
    with _connect(db_path) as db:
        result = db.execute('''INSERT OR IGNORE INTO activity_events
          (event_id,attempt_id,scenario_id,student_id,started_utc,occurred_utc,event_type,event_json)
          VALUES (?,?,?,?,?,?,?,?)''',
          (key, _attempt_key(scenario, student, started), scenario, student, started, occurred, event_type, payload))
        return result.rowcount == 1


def save_report(report: dict, db_path: str | Path | None = None) -> bool:
    """Save a completed attempt exactly once; return True only for a new row."""
    scenario = report['scenario_id']
    started, completed = report['started_utc'], report['completed_utc']
    if not completed:
        raise ValueError('Cannot save an unfinished attempt')
    student = normalize_student_id(report.get('student_id'))
    metrics = report['metrics']
    score, max_score = int(metrics['score']), int(metrics['max_score'])
    if max_score <= 0 or not (0 <= score <= max_score):
        raise ValueError('Invalid score range')
    data = dict(report, student_id=student)
    with _connect(db_path) as db:
        result = db.execute('''INSERT OR IGNORE INTO attempts
          (attempt_id,scenario_id,student_id,started_utc,completed_utc,score,max_score,
           score_percent,duration_seconds,mistake_count,result_json)
          VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
          (_attempt_key(scenario, student, started), scenario, student, started, completed,
           score, max_score, round(score/max_score*100, 1),
           _duration(started, completed), int(metrics.get('total_errors', 0)),
           json.dumps(data, ensure_ascii=False)))
        return result.rowcount == 1


def _row_to_dict(rows):
    cols = ('Scenario','Student ID','Started (UTC)','Completed (UTC)',
            'Score','Maximum','Score (%)','Duration (seconds)','Mistakes')
    output=[]
    for r in rows:
        record=dict(zip(cols,r[:9]))
        payload=json.loads(r[9])
        record['Training mode']=payload.get('mode') or 'Seven-stage guided'
        diagnosis=payload.get('diagnosis')
        record['Diagnosis correct']=diagnosis.get('correct') if isinstance(diagnosis,dict) else None
        output.append(record)
    return output


def student_attempts(student_id: str, db_path: str | Path | None = None) -> list[dict]:
    student = normalize_student_id(student_id)
    with _connect(db_path) as db:
        rows = db.execute('''SELECT scenario_id,student_id,started_utc,completed_utc,
           score,max_score,score_percent,duration_seconds,mistake_count,result_json
           FROM attempts WHERE upper(student_id) = ?
           ORDER BY scenario_id,started_utc,completed_utc,attempt_id''', (student,)).fetchall()
    return _row_to_dict(rows)


def all_attempts(db_path: str | Path | None = None) -> list[dict]:
    """Instructor-only class-wide report; never expose without access control."""
    with _connect(db_path) as db:
        rows = db.execute('''SELECT scenario_id,student_id,started_utc,completed_utc,
           score,max_score,score_percent,duration_seconds,mistake_count,result_json
           FROM attempts ORDER BY student_id,scenario_id,started_utc,attempt_id''').fetchall()
    return _row_to_dict(rows)


def first_second_summary(rows: list[dict]) -> list[dict]:
    """Compare EXACTLY attempt 1 vs attempt 2 in each scenario, never 1 vs latest."""
    groups = {}
    for row in rows:
        groups.setdefault(row['Scenario'], []).append(row)
    output = []
    for scenario, items in sorted(groups.items()):
        items = sorted(items, key=lambda r: (r['Started (UTC)'],r['Completed (UTC)']))
        first = items[0]
        second = items[1] if len(items) >= 2 else None
        output.append({
            'Scenario': scenario, 'Attempts': len(items),
            'Attempt 1 (%)': first['Score (%)'],
            'Attempt 2 (%)': second['Score (%)'] if second else None,
            'Score change (percentage points)': round(second['Score (%)'] - first['Score (%)'], 1) if second else None,
            'Attempt 1 time (s)': first['Duration (seconds)'],
            'Attempt 2 time (s)': second['Duration (seconds)'] if second else None,
            'Time saved (s)': first['Duration (seconds)'] - second['Duration (seconds)'] if second else None,
            'Attempt 1 mistakes': first['Mistakes'],
            'Attempt 2 mistakes': second['Mistakes'] if second else None,
            'Mistakes reduced': first['Mistakes'] - second['Mistakes'] if second else None,
        })
    return output


def improvement_summary(rows: list[dict]) -> list[dict]:
    """Backward-compatible first-vs-latest summary for existing tests."""
    groups = {}
    for row in rows:
        groups.setdefault(row['Scenario'], []).append(row)
    out = []
    for k, v in sorted(groups.items()):
        v = sorted(v, key=lambda r: (r.get('Started (UTC)',r['Completed (UTC)']),r['Completed (UTC)']))
        out.append({'Scenario':k, 'Attempts':len(v),
           'First score (%)':v[0]['Score (%)'], 'Latest score (%)':v[-1]['Score (%)'],
           'Change (percentage points)':round(v[-1]['Score (%)']-v[0]['Score (%)'],1),
           'First duration (seconds)':v[0]['Duration (seconds)'],
           'Latest duration (seconds)':v[-1]['Duration (seconds)']})
    return out


def activity_history(student_id: str, db_path: str | Path | None = None) -> list[dict]:
    student = normalize_student_id(student_id)
    with _connect(db_path) as db:
        rows = db.execute('''SELECT e.scenario_id,e.student_id,e.started_utc,
        e.occurred_utc,e.event_type,e.event_json,
        CASE WHEN a.attempt_id IS NULL THEN 'Not submitted' ELSE 'Completed' END
        FROM activity_events AS e LEFT JOIN attempts AS a ON a.attempt_id = e.attempt_id
        WHERE upper(e.student_id) = ?
        ORDER BY e.started_utc,e.occurred_utc,e.event_id''', (student,)).fetchall()
    return [dict(zip(('Scenario','Student ID','Attempt started (UTC)',
        'Event time (UTC)','Activity','Details','Attempt status'), row)) for row in rows]


def first_second_cohort(db_path: str | Path | None = None) -> list[dict]:
    groups = {}
    for row in all_attempts(db_path):
        groups.setdefault(row['Student ID'], []).append(row)
    return [dict({'Student ID':student}, **data)
            for student, rows in sorted(groups.items()) for data in first_second_summary(rows)]
