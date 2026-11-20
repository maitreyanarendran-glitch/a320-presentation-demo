"""Scenario 002: Loss of VHF1 Communication (educational synthetic case).

The supplied A320 TSM identifies three broad possible-cause families: VHF1
transceiver, VHF1 antenna, and their RF/coaxial path. This simulator uses
independently written fictional outcomes and does not reproduce or execute a
manufacturer troubleshooting procedure. Never use this model for actual maintenance.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class DiagnosticCheck:
    id: str
    name: str
    observation: str
    explanation: str
    evidence_points: int
    classification: str  # relevant, supporting, low_value, premature


CASE = {
    "id": "S002", "name": "Loss of VHF1 Communication", "ata_chapter": "23",
    "report": "A flight crew reports loss of VHF 1 communication on a simulated A320 training aircraft. The precise failure is not known. Investigate the available synthetic system evidence before making a component-level diagnosis.",
    "outcome": "In this specific fictional case, an intermittent defect in the VHF 1 antenna RF feeder path is the hidden cause. The synthetic VHF 1 radio unit and antenna are both functional. No findings here constitute an actual aircraft diagnosis.",
    "cause": "VHF 1 antenna RF feeder / coaxial signal-path fault",
}

# Results are invented for this fixed-fault educational case, not copied from a BITE/AMM/TSM.
CHECKS = (
    DiagnosticCheck("comparison", "Compare the simulated communication response of VHF 1 and VHF 2",
        "VHF 1 communication is unsuccessful. VHF 2 communication succeeds using the same audio selection.",
        "The problem appears local to the VHF 1 communication chain; common audio equipment is less suspect.", 5, "relevant"),
    DiagnosticCheck("selection", "Review simulated VHF 1 frequency selection and control status",
        "The commanded and displayed VHF 1 frequencies agree; no control-selection discrepancy is indicated.",
        "A frequency control mismatch is not supported by this model.", 3, "relevant"),
    DiagnosticCheck("monitor", "Read the synthetic VHF 1 equipment self-monitoring summary",
        "The radio self-monitor reports a generic communication-path anomaly; it does not uniquely identify an internal radio defect.",
        "An abnormal system status alone does not prove that the transceiver has failed.", 7, "relevant"),
    DiagnosticCheck("feeder", "Review the simulated antenna RF feeder-path integrity record",
        "The VHF 1 feeder path gives a repeatable intermittent loss indication in the training dataset.",
        "This is strong evidence of a defect in the connection between the radio and antenna.", 12, "relevant"),
    DiagnosticCheck("antenna", "Compare the simulated VHF 1 antenna element condition with the feeder path",
        "The antenna element is reported serviceable by the model; the anomaly remains in the signal path leading to it.",
        "Antenna-element failure becomes less likely than the RF feeder-path fault.", 8, "relevant"),
    DiagnosticCheck("audio", "Review simulated microphone and receive-audio indications",
        "Audio indications are nominal on the common crew audio path during a second-radio comparison.",
        "This is supporting evidence only; it does not isolate the VHF 1 RF chain.", 0, "supporting"),
    DiagnosticCheck("power", "Review simulated power and control inputs for the VHF 1 transceiver",
        "The unit's simulated supply and control status remain within expected training limits.",
        "Power loss is not indicated, but additional RF-path evidence is needed.", 0, "supporting"),
    DiagnosticCheck("reset", "Request a simulated general communications reset before isolating the symptom",
        "The fictional reset does not affect the reported VHF 1 anomaly.",
        "A broad reset gives little useful localisation evidence in this exercise.", 0, "low_value"),
    DiagnosticCheck("replacement", "Recommend immediate VHF 1 transceiver replacement without supporting tests",
        "No maintenance action occurs. The simulation records an unsupported replacement recommendation.",
        "Premature component replacement is penalised; identify evidence first.", 0, "premature"),
)

DIAGNOSES = (
    "VHF 1 transceiver internal failure",
    "VHF 1 antenna element failure",
    CASE["cause"],
    "Shared cockpit microphone / receive-audio system fault",
    "VHF 1 frequency-control indication fault",
)


def get_check(check_id: str) -> DiagnosticCheck:
    return next(x for x in CHECKS if x.id == check_id)


def scoring(actions: list[dict], diagnosis: str) -> dict:
    """Rubric: diagnosis 50 + relevant evidence 35 + investigation efficiency 15."""
    seen = set()
    unique = []
    for row in actions:
        if row["test_id"] not in seen:
            seen.add(row["test_id"])
            unique.append(get_check(row["test_id"]))
    evidence = min(35, sum(item.evidence_points for item in unique))
    deduction = sum(8 if t.classification == "premature" else 3 if t.classification == "low_value" else 0 for t in unique)
    deduction += max(0, len(unique) - 5) * 2
    efficiency = max(0, 15 - deduction)
    correct = diagnosis == CASE["cause"]
    return {
        "score": (50 if correct else 0) + evidence + efficiency,
        "max_score": 100,
        "diagnosis_points": 50 if correct else 0,
        "evidence_points": evidence,
        "efficiency_points": efficiency,
        "diagnosis_correct": correct,
        "checks_completed": len(unique),
        "total_errors": sum(t.classification in ("premature", "low_value") for t in unique) + (0 if correct else 1),
        "low_value_actions": sum(t.classification == "low_value" for t in unique),
        "premature_actions": sum(t.classification == "premature" for t in unique),
        "mistakes": {**{c: sum(t.classification == c for t in unique) for c in ("low_value", "premature") if any(t.classification == c for t in unique)}, **({"diagnosis": 1} if not correct else {})},
    }


def build_report(student_id: str, mode: str, started: str, completed: str,
                 actions: list[dict], diagnosis: str, explanation: str) -> dict:
    return {
        "schema_version": "2.0", "scenario_id": CASE["id"],
        "scenario": {"id": CASE["id"], "name": CASE["name"], "ata_chapter": CASE["ata_chapter"],
                     "simulated_outcome": CASE["outcome"]},
        "student_id": student_id.strip() or "Anonymous", "mode": mode,
        "started_utc": started, "completed_utc": completed,
        "metrics": scoring(actions, diagnosis),
        "diagnosis": {"selected": diagnosis, "expected": CASE["cause"],
                      "correct": diagnosis == CASE["cause"], "reasoning": explanation},
        "diagnostic_actions": list(actions),
    }
