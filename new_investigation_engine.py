"""Reusable scoring/report support for the independently written S003/S004 cases."""
from __future__ import annotations
from datetime import datetime, timezone
from new_cases import CASES


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def checks_for(case_id):
    return [dict(zip(('id', 'name', 'observation', 'explanation', 'evidence_points', 'classification'), row))
            for row in CASES[case_id]['checks']]


def evaluate(case_id, actions, diagnosis):
    case = CASES[case_id]
    available = {item['id']: item for item in checks_for(case_id)}
    unique = []
    seen = set()
    for row in actions:
        check_id = row['test_id']
        if check_id not in available:
            raise ValueError(f'Unknown diagnostic check: {check_id}')
        if check_id not in seen:
            seen.add(check_id)
            unique.append(available[check_id])
    evidence = min(35, sum(c['evidence_points'] for c in unique))
    low = sum(c['classification'] == 'low_value' for c in unique)
    premature = sum(c['classification'] == 'premature' for c in unique)
    efficiency = max(0, 15 - 3 * low - 8 * premature - max(0, len(unique)-5)*2)
    correct = diagnosis == case['cause']
    return {
        'score': (50 if correct else 0) + evidence + efficiency,
        'max_score': 100,
        'diagnosis_points': 50 if correct else 0,
        'evidence_points': evidence,
        'efficiency_points': efficiency,
        'diagnosis_correct': correct,
        'checks_completed': len(unique),
        'total_errors': low + premature + (0 if correct else 1),
        'low_value_actions': low,
        'premature_actions': premature,
        'mistakes': {**({'low_value': low} if low else {}), **({'premature': premature} if premature else {}),
                     **({'diagnosis': 1} if not correct else {})},
    }


def build_report(case_id, student_id, mode, started, completed, actions, diagnosis, reasoning):
    case = CASES[case_id]
    return {
        'schema_version': '2.0',
        'scenario_id': case_id,
        'scenario': {
            'id': case_id, 'name': case['name'], 'ata_chapter': case['ata_chapter'],
            'simulated_outcome': case['simulated_outcome'],
        },
        'student_id': (student_id or '').strip() or 'Anonymous',
        'mode': mode,
        'started_utc': started,
        'completed_utc': completed,
        'metrics': evaluate(case_id, actions, diagnosis),
        'diagnosis': {
            'selected': diagnosis, 'expected': case['cause'], 'correct': diagnosis == case['cause'],
            'reasoning': reasoning,
        },
        'diagnostic_actions': list(actions),
    }


def duration_text(start, end):
    try:
        a = datetime.fromisoformat(start.replace('Z', '+00:00'))
        b = datetime.fromisoformat(end.replace('Z', '+00:00'))
        seconds = max(0, int((b-a).total_seconds()))
        return f'{seconds // 60} min {seconds % 60} sec'
    except (AttributeError, TypeError, ValueError):
        return 'Unavailable'
