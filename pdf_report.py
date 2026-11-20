"""Downloadable assessment PDF for an educational fault-isolation scenario.

The renderer is driven by scenario metadata and history, so future scenarios
can use the same PDF generator without creating new templates.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from html import escape
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether,
    PageBreak, HRFlowable,
)

NAVY = colors.HexColor('#152943')
BLUE = colors.HexColor('#225a86')
TEAL = colors.HexColor('#007f78')
INK = colors.HexColor('#233246')
MUTED = colors.HexColor('#586a80')
PALE = colors.HexColor('#f2f6fa')
LINE = colors.HexColor('#dce5ee')
GREEN = colors.HexColor('#176b4b')
RED = colors.HexColor('#ab3640')


def _p(value: object) -> str:
    """Escape all user-entered or scenario-provided text for ReportLab markup."""
    if value is None or str(value) == '':
        return 'Not provided'
    return escape(str(value)).replace('\n', '<br/>')


def _read_time(value: str | None):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def _utc_text(value: str | None) -> str:
    dt = _read_time(value)
    return dt.strftime('%d %b %Y, %H:%M UTC') if dt else 'Not recorded'


def _duration(start: str | None, end: str | None) -> str:
    a, b = _read_time(start), _read_time(end)
    if not a or not b or b < a:
        return 'Not available'
    seconds = int((b - a).total_seconds())
    return f'{seconds // 3600}h {(seconds % 3600) // 60}m {seconds % 60}s' if seconds >= 3600 else f'{seconds // 60}m {seconds % 60}s'


def _page_chrome(canv, doc):
    canv.saveState()
    width, height = A4
    canv.setFillColor(NAVY)
    canv.rect(0, height - 15 * mm, width, 15 * mm, fill=1, stroke=0)
    canv.setFillColor(colors.white)
    canv.setFont('Helvetica-Bold', 9)
    canv.drawString(16 * mm, height - 9.5 * mm, 'A320  /  TRAINING & ASSESSMENT')
    canv.setFont('Helvetica', 7.3)
    canv.drawRightString(width - 16 * mm, height - 9.5 * mm, 'EDUCATIONAL SIMULATION')
    canv.setStrokeColor(LINE)
    canv.line(16 * mm, 16 * mm, width - 16 * mm, 16 * mm)
    canv.setFillColor(MUTED)
    canv.setFont('Helvetica', 7.2)
    canv.drawString(16 * mm, 11 * mm, 'Not approved maintenance data. Not evidence of aircraft airworthiness.')
    canv.drawRightString(width - 16 * mm, 11 * mm, f'Page {doc.page}')
    canv.restoreState()


def build_assessment_pdf(report: dict) -> bytes:
    """Build a report from one completed attempt. Returns PDF bytes (no file needed).

    Required: report['metrics'] and report['decisions'].
    The report deliberately labels the score as a training score, not a validated
    measurement of competence or a real-world maintenance certification.
    """
    metrics = report.get('metrics') or {}
    decisions = list(report.get('decisions') or [])
    scenario = report.get('scenario') or {}
    title = scenario.get('name') or report.get('scenario_name') or 'Avionics fault isolation exercise'
    ata = scenario.get('ata_chapter') or report.get('ata_chapter') or 'N/A'
    sid = report.get('scenario_id', 'S001')
    score = int(metrics.get('score', 0))
    max_score = int(metrics.get('max_score', 0))
    errors = int(metrics.get('total_errors', sum(not x.get('correct', False) for x in decisions)))
    completed = int(metrics.get('completed', sum(bool(x.get('correct', False)) for x in decisions)))
    total_stages = int(metrics.get('total_stages', completed))
    mistakes = metrics.get('mistakes') or dict(Counter(
        str(x.get('category', 'other')) for x in decisions if not x.get('correct', False)
    ))
    correct_actions = sum(bool(x.get('correct', False)) for x in decisions)
    attempts = len(decisions)
    score_percent = 100 * score / max_score if max_score else 0
    first_pass = sum(1 for idx, item in enumerate(decisions)
                     if item.get('correct', False) and not any(
                         prior.get('stage') == item.get('stage') and not prior.get('correct', False)
                         for prior in decisions[:idx]))
    first_pass_pct = 100 * first_pass / total_stages if total_stages else 0

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='RptTitle', fontName='Helvetica-Bold', fontSize=20, leading=24,
                              textColor=NAVY, spaceAfter=8))
    styles.add(ParagraphStyle(name='RptSubtitle', fontName='Helvetica', fontSize=9.1, leading=13,
                              textColor=MUTED))
    styles.add(ParagraphStyle(name='RptSection', fontName='Helvetica-Bold', fontSize=11, leading=14,
                              textColor=NAVY, spaceBefore=12, spaceAfter=6, keepWithNext=True))
    styles.add(ParagraphStyle(name='RptBody', fontName='Helvetica', fontSize=8.6, leading=12.8,
                              textColor=INK))
    styles.add(ParagraphStyle(name='RptSmall', fontName='Helvetica', fontSize=7.7, leading=10.2,
                              textColor=INK))
    styles.add(ParagraphStyle(name='RptNote', fontName='Helvetica', fontSize=7.6, leading=11,
                              textColor=MUTED))
    styles.add(ParagraphStyle(name='RptTableHead', fontName='Helvetica-Bold', fontSize=7.6,
                              leading=9.5, textColor=colors.white))
    styles.add(ParagraphStyle(name='RptTable', fontName='Helvetica', fontSize=7.6, leading=10.1,
                              textColor=INK))
    styles.add(ParagraphStyle(name='RptTableBold', fontName='Helvetica-Bold', fontSize=7.6,
                              leading=10.1, textColor=INK))
    styles.add(ParagraphStyle(name='RptMetric', fontName='Helvetica-Bold', fontSize=22,
                              leading=25, textColor=NAVY, alignment=TA_CENTER))
    styles.add(ParagraphStyle(name='RptMetricLabel', fontName='Helvetica', fontSize=8,
                              leading=11, textColor=MUTED, alignment=TA_CENTER))

    content = BytesIO()
    doc = SimpleDocTemplate(content, pagesize=A4,
                            rightMargin=16 * mm, leftMargin=16 * mm,
                            topMargin=24 * mm, bottomMargin=23 * mm,
                            title=f'{sid} - A320 Training Assessment Report',
                            author='A320 Avionics Fault Isolation Trainer')
    width = A4[0] - 32 * mm
    P = lambda value, style='RptBody': Paragraph(_p(value), styles[style])
    blocks = []
    blocks.append(P('Student performance report', 'RptTitle'))
    blocks.append(P(f'{sid} | ATA {ata} | {title}', 'RptSubtitle'))
    blocks.append(Spacer(1, 10))

    metric_cards = Table([
        [P(f'{score} / {max_score}', 'RptMetric'),
         P(f'{score_percent:.1f}%', 'RptMetric'),
         P(str(errors), 'RptMetric'),
         P(f'{completed}/{total_stages}', 'RptMetric')],
        [P('TRAINING SCORE', 'RptMetricLabel'),
         P('SCORE PERCENT', 'RptMetricLabel'),
         P('INCORRECT CHOICES', 'RptMetricLabel'),
         P('STAGES COMPLETED', 'RptMetricLabel')],
    ], colWidths=[width / 4] * 4, rowHeights=[37, 23])
    metric_cards.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PALE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOX', (0, 0), (-1, -1), .7, LINE),
        ('LINEBEFORE', (1, 0), (-1, -1), .7, LINE),
        ('TOPPADDING', (0, 0), (-1, 0), 7),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 7),
    ]))
    blocks.append(metric_cards)

    blocks.append(P('Session information', 'RptSection'))
    def table_key_value(rows):
        t = Table([[P(label, 'RptTableBold'), P(val, 'RptTable')] for label, val in rows],
                  colWidths=[width * .26, width * .74], hAlign='LEFT')
        t.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, PALE]),
            ('LINEBELOW', (0, 0), (-1, -2), .35, LINE),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 7),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        return t
    blocks.append(table_key_value([
        ('Student ID', report.get('student_id') or 'Not provided'),
        ('Scenario', title),
        ('Started (UTC)', _utc_text(report.get('started_utc'))),
        ('Completed (UTC)', _utc_text(report.get('completed_utc'))),
        ('Time elapsed', _duration(report.get('started_utc'), report.get('completed_utc'))),
    ]))

    blocks.append(P('Decision-making indicators', 'RptSection'))
    blocks.append(P(
        f'First-attempt success: {first_pass} of {total_stages} stages ({first_pass_pct:.1f}%). '
        f'Correct choices: {correct_actions} of {attempts} submitted actions. '
        f'The training score gives 10 points per completed stage minus 2 points per wrong attempt at that stage (minimum 0).',
        'RptBody'))
    blocks.append(Spacer(1, 8))
    blocks.append(P('Recurring mistake categories', 'RptSection'))
    if mistakes:
        cat_rows = [[P('Category', 'RptTableHead'), P('Count', 'RptTableHead'),
                     P('Suggested learning focus', 'RptTableHead')]]
        guidance = {
            'verification': 'Verify evidence and results before closing an exercise.',
            'scope': 'Limit the investigation to the affected subsystem first.',
            'assumption': 'Distinguish a reported symptom from a confirmed root cause.',
            'test_selection': 'Select diagnostic tests that address the observed symptom.',
            'result_interpretation': 'Use observed test evidence to decide the next branch.',
            'premature_replacement': 'Collect evidence before considering replacement.',
            'preparation': 'Establish the applicable configuration and references.',
            'documentation': 'Retain observations and document the training conclusion.',
        }
        for category, count in sorted(mistakes.items(), key=lambda pair: (-pair[1], pair[0])):
            name = str(category).replace('_', ' ').title()
            cat_rows.append([P(name, 'RptTable'), P(count, 'RptTable'),
                             P(guidance.get(str(category), 'Review why this diagnostic action was inappropriate.'), 'RptTable')])
        cats = Table(cat_rows, colWidths=[width * .27, width * .12, width * .61], repeatRows=1)
        cats.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, 1), (-1, -2), .3, LINE),
        ]))
        blocks.append(cats)
    else:
        blocks.append(P('No incorrect choices were recorded in this attempt.', 'RptBody'))

    blocks.append(Spacer(1, 9))
    outcome = scenario.get('simulated_outcome')
    if outcome and completed == total_stages:
        blocks.append(P('Simulated exercise outcome', 'RptSection'))
        blocks.append(P(outcome, 'RptBody'))
        blocks.append(Spacer(1, 7))
    blocks.append(P('Important: This is an educational software assessment, not proof of real-aircraft troubleshooting competence. '
                    'The scenario uses simulated evidence and must not be used as approved Airbus maintenance instructions.', 'RptNote'))

    blocks.append(PageBreak())
    blocks.append(P('Decision history', 'RptTitle'))
    blocks.append(P('One row per submitted choice, including retries and incorrect selections.', 'RptSubtitle'))
    blocks.append(Spacer(1, 9))
    history_rows = [[P('#', 'RptTableHead'), P('Stage', 'RptTableHead'),
                     P('Diagnostic action selected', 'RptTableHead'),
                     P('Result', 'RptTableHead'), P('Category', 'RptTableHead')]]
    for i, item in enumerate(decisions, 1):
        correct = bool(item.get('correct', False))
        history_rows.append([
            P(i, 'RptTable'),
            P(item.get('stage_title') or item.get('stage', '-'), 'RptTable'),
            P(item.get('choice', '-'), 'RptTable'),
            P('Correct' if correct else 'Incorrect', 'RptTable'),
            P(str(item.get('category', '-')).replace('_', ' ').title(), 'RptTable'),
        ])
    if not decisions:
        history_rows.append([P('-'), P('-'), P('No decisions recorded'), P('-'), P('-')])
    history = Table(history_rows, colWidths=[width * .05, width * .20, width * .46,
                                            width * .13, width * .16], repeatRows=1, hAlign='LEFT')
    history.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('LINEBELOW', (0, 1), (-1, -2), .3, LINE),
    ]))
    blocks.append(history)
    blocks.append(Spacer(1, 12))
    blocks.append(P('Results are calculated from this attempt only. CSV and JSON exports contain more detailed timestamped records. '
                    'A future multi-scenario edition can use this same PDF format.', 'RptNote'))
    doc.build(blocks, onFirstPage=_page_chrome, onLaterPages=_page_chrome)
    data = content.getvalue()
    if not data.startswith(b'%PDF-'):
        raise RuntimeError('PDF creation failed')
    return data
