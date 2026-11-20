"""Reusable report generator for investigation-format assessments; legacy handled separately."""
from __future__ import annotations
from datetime import datetime, timezone
from html import escape
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

NAVY = colors.HexColor('#152943')
BLUE = colors.HexColor('#225A86')
INK = colors.HexColor('#233246')
GREY = colors.HexColor('#586A80')
PALE = colors.HexColor('#F1F5FA')
RULE = colors.HexColor('#DCE5EE')


def _text(value):
    return escape(str(value if value is not None else '-')).replace('\n', '<br/>')


def _time(value):
    try:
        d = datetime.fromisoformat(value.replace('Z', '+00:00')).astimezone(timezone.utc)
        return d.strftime('%d %b %Y, %H:%M UTC')
    except (ValueError, TypeError, AttributeError):
        return '-'


def _duration(first, second):
    try:
        a = datetime.fromisoformat(first.replace('Z', '+00:00'))
        b = datetime.fromisoformat(second.replace('Z', '+00:00'))
        n = max(0, int((b-a).total_seconds()))
        return f'{n // 60} min {n % 60} sec'
    except (ValueError, TypeError, AttributeError):
        return '-'


def _page(canvas, doc):
    w, h = A4
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, h-22*mm, w, 22*mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont('Helvetica-Bold', 9)
    canvas.drawString(17*mm, h-14*mm, 'A320  /  TRAINING & ASSESSMENT')
    canvas.setFont('Helvetica', 8)
    canvas.drawRightString(w-17*mm, h-14*mm, 'SYNTHETIC EDUCATIONAL CASE')
    canvas.setStrokeColor(RULE)
    canvas.line(17*mm, 15*mm, w-17*mm, 15*mm)
    canvas.setFont('Helvetica', 7)
    canvas.setFillColor(GREY)
    canvas.drawString(17*mm, 10*mm, 'Training simulation only - not approved aircraft maintenance data')
    canvas.drawRightString(w-17*mm, 10*mm, f'Page {doc.page}')
    canvas.restoreState()


def build_assessment_pdf(report: dict) -> bytes:
    if str(report.get('schema_version', '')).split('.')[0] != '2':
        raise ValueError('Expected investigation report schema 2.x')
    metric = report['metrics']
    case = report['scenario']
    diagnosis = report['diagnosis']
    actions = report['diagnostic_actions']
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='I_Title', fontName='Helvetica-Bold', fontSize=19, leading=23, textColor=NAVY, spaceAfter=8))
    styles.add(ParagraphStyle(name='I_Section', fontName='Helvetica-Bold', fontSize=11, leading=14, textColor=NAVY, spaceBefore=12, spaceAfter=6, keepWithNext=True))
    styles.add(ParagraphStyle(name='I_Base', fontName='Helvetica', fontSize=8.5, leading=12.4, textColor=INK))
    styles.add(ParagraphStyle(name='I_Small', fontName='Helvetica', fontSize=7.6, leading=10.3, textColor=INK))
    styles.add(ParagraphStyle(name='I_Hint', fontName='Helvetica', fontSize=8, leading=11.2, textColor=GREY))
    styles.add(ParagraphStyle(name='I_Head', fontName='Helvetica-Bold', fontSize=7.5, leading=9, textColor=colors.white))
    styles.add(ParagraphStyle(name='I_Big', fontName='Helvetica-Bold', fontSize=19, leading=22, textColor=NAVY, alignment=TA_CENTER))
    styles.add(ParagraphStyle(name='I_Caption', fontName='Helvetica', fontSize=7.2, leading=10, textColor=GREY, alignment=TA_CENTER))
    P = lambda x, s='I_Base': Paragraph(_text(x), styles[s])
    out=BytesIO()
    doc=SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=28*mm, bottomMargin=22*mm,
                          title=f"{report['scenario_id']} - A320 Investigation Report", author='A320 Training Simulator')
    usable=A4[0]-34*mm
    story=[P('Student investigation assessment', 'I_Title'),
           P(f"{case['id']} | ATA {case['ata_chapter']} | {case['name']}", 'I_Hint'), Spacer(1, 10)]
    metrics = [
        (f"{metric['score']} / {metric['max_score']}", 'TOTAL SCORE'),
        ('Correct' if diagnosis['correct'] else 'Incorrect', 'FINAL DIAGNOSIS'),
        (f"{metric['evidence_points']} / 35", 'EVIDENCE'),
        (f"{metric['efficiency_points']} / 15", 'EFFICIENCY'),
    ]
    table=Table([[P(a, 'I_Big') for a,b in metrics],[P(b, 'I_Caption') for a,b in metrics]], colWidths=[usable/4]*4, rowHeights=[33,22])
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE), ('BOX',(0,0),(-1,-1),.7,RULE),
                              ('LINEBEFORE',(1,0),(-1,-1),.7,RULE), ('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
    story.append(table)
    story.append(P('Session', 'I_Section'))
    rows = [
        ('Student ID',report.get('student_id','anonymous')),
        ('Training mode', report.get('mode','-')),
        ('Started',_time(report.get('started_utc'))),
        ('Completed',_time(report.get('completed_utc'))),
        ('Duration',_duration(report.get('started_utc'),report.get('completed_utc'))),
        ('Checks completed',str(metric['checks_completed'])),
    ]
    detail=Table([[P(k,'I_Small'),P(v,'I_Small')] for k,v in rows],colWidths=[usable*.27,usable*.73])
    detail.setStyle(TableStyle([('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.white,PALE]),
                                ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story.append(detail)
    story.append(P('Diagnosis and justification', 'I_Section'))
    story.append(P(f"Student diagnosis: {diagnosis['selected']}"))
    story.append(Spacer(1,5))
    story.append(P('Student reasoning: ' + (diagnosis.get('reasoning') or 'No reasoning entered.')))
    story.append(Spacer(1,5))
    story.append(P('Simulated case finding: ' + case.get('simulated_outcome','-')))
    story.append(P('Scoring and learning notes', 'I_Section'))
    story.append(P(
        f"Diagnosis: {metric['diagnosis_points']}/50; relevant evidence: {metric['evidence_points']}/35; "
        f"efficient investigation: {metric['efficiency_points']}/15. "
        f"Low-value checks: {metric['low_value_actions']}; premature actions: {metric['premature_actions']}. "
        'Free-text reasoning is recorded but is not automatically graded.', 'I_Base'))
    story.append(Spacer(1,7))
    story.append(P('Individual learning feedback', 'I_Section'))
    feedback = []
    if not metric['diagnosis_correct']:
        feedback.append('Re-evaluate why the observed evidence did not support the selected cause. Compare the strongest checks with the disclosed synthetic case outcome.')
    if metric['evidence_points'] < 25:
        feedback.append('Collect more discriminating evidence in the next attempt before committing to a diagnosis.')
    if metric['low_value_actions']:
        feedback.append('Reduce checks that provide little localisation value; prioritise evidence directly linked to the observed symptom.')
    if metric['premature_actions']:
        feedback.append('Avoid suggesting component replacement before establishing sufficient fault-isolation evidence.')
    if not (diagnosis.get('reasoning') or '').strip():
        feedback.append('Provide a written rationale linking the observations to the selected fault cause.')
    if not feedback:
        feedback.append('The investigation was completed with well-selected evidence. Repeat in Independent Assessment mode to test unaided reasoning.')
    for tip in feedback:
        story.append(P('- ' + tip, 'I_Small'))
        story.append(Spacer(1, 3))
    story.append(Spacer(1, 4))
    story.append(P('Synthetic evidence and educational decisions do not demonstrate real-aircraft maintenance competence. Do not use this report as approved maintenance information.', 'I_Hint'))
    story.append(PageBreak())
    story.append(P('Diagnostic evidence log', 'I_Title'))
    story.append(P('Checks selected by the student, in the order performed. All observations are synthetic.', 'I_Hint'))
    story.append(Spacer(1,9))
    hdr=[P('#','I_Head'),P('Selected diagnostic check','I_Head'),P('Simulated observation','I_Head'),P('Type','I_Head')]
    data=[hdr]
    for i, action in enumerate(actions, 1):
        data.append([P(i,'I_Small'),P(action['label'],'I_Small'),P(action['result'],'I_Small'),P(action['classification'].replace('_',' ').title(),'I_Small')])
    if not actions:
        data.append([P('-','I_Small'),P('None','I_Small'),P('-','I_Small'),P('-','I_Small')])
    log=Table(data,colWidths=[usable*.05, usable*.35,usable*.44,usable*.16],repeatRows=1,hAlign='LEFT')
    log.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white, PALE]),
                            ('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,1),(-1,-2),.3,RULE),
                            ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
                            ('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4)]))
    story.append(log)
    story.append(Spacer(1,12))
    story.append(P('All observations are independently written fictional training data; not Airbus maintenance instructions.', 'I_Hint'))
    doc.build(story, onFirstPage=_page, onLaterPages=_page)
    pdf=out.getvalue()
    if not pdf.startswith(b'%PDF-'):
        raise RuntimeError('PDF output is invalid')
    return pdf
