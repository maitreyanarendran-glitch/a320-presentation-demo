"""Original educational decision-tree exercise. Not approved maintenance instructions."""
from dataclasses import dataclass
from typing import Dict, Tuple

@dataclass(frozen=True)
class Choice:
    label: str
    feedback: str
    category: str = "sequence"

@dataclass(frozen=True)
class Stage:
    title: str
    prompt: str
    choices: Tuple[Choice, ...]
    correct: int
    observation: str
    next_stage: str | None

SCENARIO = {
 "setup": Stage("1 · Job setup", "A cabin audio report identifies one or two adjacent loudspeakers with no output. What should you do first in this training exercise?", (
    Choice("Review the reported symptom, aircraft configuration, and applicable approved task references.", "Correct. Establish the reported fault and applicable configuration before testing.", "preparation"),
    Choice("Immediately replace all nearby loudspeakers.", "Premature replacement: establish the test pathway first.", "premature_replacement"),
    Choice("Replace a control display to see whether the symptom changes.", "This action is not justified by the reported audio symptom.", "unrelated_system"),
    Choice("Declare the issue cleared without collecting evidence.", "There is no evidence that the condition has cleared.", "verification"),
    Choice("Skip documentation and begin disconnecting components.", "Preparation and approved references come before simulated intervention.", "preparation"),
    Choice("Perform an unrelated navigation-system check.", "Choose checks that address the reported cabin audio condition.", "unrelated_system")
 ),0,"Training setup accepted. The reported symptom is isolated to a small cabin speaker group.","confirm"),
 "confirm": Stage("2 · Fault confirmation", "Which evidence-gathering step best confirms the reported cabin loudspeaker symptom?", (
    Choice("Inspect an unrelated exterior lighting indication.", "Not relevant to the cabin loudspeaker symptom.", "unrelated_system"),
    Choice("Use the applicable simulated cabin-audio system test and review diagnostic indications.", "Correct. Confirm the symptom and check diagnostic evidence before isolation.", "test_selection"),
    Choice("Replace the power source before performing any test.", "Replacement is premature without test evidence.", "premature_replacement"),
    Choice("Assume the operator's report proves the exact root cause.", "A symptom does not establish a root cause.", "assumption"),
    Choice("Skip the check and sign off the defect.", "The reported fault must be confirmed and resolved.", "verification"),
    Choice("Carry out a propulsion performance test instead.", "Propulsion performance is unrelated to this reported defect.", "unrelated_system")
 ),1,"Simulated test: the affected speakers remain silent. No specific diagnostic message is returned.","branch"),
 "branch": Stage("3 · Interpret diagnostic result", "The cabin-audio test reproduces the symptom but returns no specific diagnostic message. What is the best next step?", (
    Choice("Apply an unrelated message-specific troubleshooting branch.", "No matching message was observed.", "result_interpretation"),
    Choice("End the scenario because no message appeared.", "Absence of a message does not mean the reported symptom has disappeared.", "assumption"),
    Choice("Proceed along the symptom-based isolation path for the affected speaker group.", "Correct. Use the symptom-based branch when the failure is confirmed without a diagnostic message.", "result_interpretation"),
    Choice("Disregard the functional test result.", "Test evidence must inform your next decision.", "result_interpretation"),
    Choice("Troubleshoot all aircraft audio systems simultaneously.", "Start with the affected subsystem and available evidence.", "scope"),
    Choice("Record the defect as cleared.", "The malfunction remains present.", "verification")
 ),2,"Training pathway selected: symptom-based fault isolation.","speaker"),
 "speaker": Stage("4 · First isolation action", "Under the selected training pathway, which controlled action comes first?", (
    Choice("Replace the associated cabin control computer without evidence.", "Do not jump to a different major component at this stage.", "premature_replacement"),
    Choice("Inspect an unrelated lighting circuit.", "This does not isolate the reported audio malfunction.", "unrelated_system"),
    Choice("Perform the simulated loudspeaker intervention, then repeat the functional test.", "Correct. Evaluate the affected end component and re-test the symptom.", "test_selection"),
    Choice("Clear the defect as soon as the component is changed.", "A change alone does not prove the defect is resolved.", "verification"),
    Choice("Power-cycle every aircraft system without a plan.", "Use a specific, relevant and controlled diagnostic action.", "scope"),
    Choice("Switch to the aircraft navigation database.", "Unrelated to the fault being isolated.", "unrelated_system")
 ),2,"Simulated result: affected loudspeakers have been assessed, but the no-audio symptom persists.","upstream"),
 "upstream": Stage("5 · Next isolation action", "The symptom remains after the first controlled action. Which step best follows the training pathway?", (
    Choice("Repeat the same action indefinitely without examining the result.", "Repeating without a reason does not advance fault isolation.", "repetition"),
    Choice("Treat the unresolved symptom as confirmation of a faulty loudspeaker.", "A continuing symptom does not support that conclusion.", "assumption"),
    Choice("Close the defect and stop testing.", "The malfunction has not been resolved.", "verification"),
    Choice("Evaluate the associated upstream audio interface through a simulated controlled intervention, then re-test.", "Correct. Move systematically upstream and assess the resulting evidence.", "test_selection"),
    Choice("Run an unrelated flight-control actuator test.", "This does not address the cabin speaker circuit.", "unrelated_system"),
    Choice("Change multiple subsystems together so the result cannot be attributed.", "Changing many variables prevents useful isolation.", "scope")
 ),3,"Simulated result: the speaker group is still silent after the upstream interface intervention.","wiring"),
 "wiring": Stage("6 · Continue isolation", "Both earlier simulated interventions failed to resolve the fault. What is the next appropriate diagnostic direction?", (
    Choice("Return to an unrelated system and ignore the prior tests.", "Use the evidence accumulated so far.", "unrelated_system"),
    Choice("Perform a controlled simulated interconnection integrity assessment using the approved reference pathway.", "Correct. The sequence now calls for checking interconnection integrity in this simulation.", "test_selection"),
    Choice("Repeat replacements of unrelated components.", "The diagnostic sequence should narrow, not expand, the scope.", "premature_replacement"),
    Choice("Stop because there is no explicit failure message.", "A confirmed symptom still requires resolution.", "assumption"),
    Choice("Record the issue as fixed without retesting.", "The evidence does not support clearance.", "verification"),
    Choice("Perform an unrelated engine indication check.", "Not relevant to cabin loudspeaker output.", "unrelated_system")
 ),1,"Simulated finding: interconnection integrity fails. After a simulated correction, the speaker output is restored.","closeup"),
 "closeup": Stage("7 · Verification and close-up", "The simulated correction restores cabin audio. What is the best way to finish the exercise?", (
    Choice("Erase the earlier test record.", "Previous observations are part of the diagnostic evidence.", "documentation"),
    Choice("Sign off immediately without repeating the audio test.", "Verification must demonstrate that the symptom is resolved.", "verification"),
    Choice("Replace another unrelated item just in case.", "Unnecessary work does not improve fault-isolation logic.", "premature_replacement"),
    Choice("Repeat the relevant simulated operational check, record the results, and complete the exercise close-up.", "Correct. Verify the outcome and document the decision path.", "verification"),
    Choice("Ignore the restored output and restart all steps.", "The symptom should be verified, not ignored.", "repetition"),
    Choice("Skip close-up and mark all systems serviceable.", "The training exercise cannot establish aircraft-wide serviceability.", "scope")
 ),3,"Simulated repeat test: normal output confirmed for the affected speaker group. Scenario complete.",None)
}


# Refinements: six plausible *system-related* decisions at every stage. These are
# independently authored educational alternatives, not Airbus procedure text.
# The prior 7-stage/70-point score and stage indices remain unchanged.
_REFINED = {
 "setup": (
    "A report identifies two neighbouring cabin speakers with no output. Before interpreting the likely cause, which information is essential to establish the scope of this exercise?",
    (
     Choice("Confirm the speaker locations, symptom history, configuration and applicable technical reference before selecting tests.", "The extent and equipment configuration must be established so subsequent evidence is meaningful.", "preparation"),
     Choice("Replace the two reported speakers first, then determine which cabin zone they were assigned to.", "That substitutes a component before establishing the symptom and selected configuration.", "premature_replacement"),
     Choice("Review only the central CIDS fault summary and begin with whichever unit has the newest historic entry.", "A historic message alone may be unrelated; first correlate it with the affected speakers and configuration.", "assumption"),
     Choice("Request a full-cabin announcement test without identifying the affected rows or recording the fault boundary.", "A broad check can be informative, but it cannot reliably localise the reported speaker pair on its own.", "scope"),
     Choice("Begin evaluating the nearest wiring connector before documenting the affected speaker group.", "An electrical finding would be difficult to interpret without knowing the relevant group and reference configuration.", "preparation"),
     Choice("Compare the cabin audio level setting against another zone and assume the configurations are identical.", "A comparison alone does not establish that the zones share the same configuration.", "assumption"),
    )),
 "confirm": (
    "The report has been scoped to a specific cabin zone. Which next check would best establish whether the reported loss is reproducible?",
    (
     Choice("Read the latest CIDS maintenance history without a targeted audio functional check.", "Historic records help, but they do not independently reproduce the active speaker symptom.", "verification"),
     Choice("Run a targeted simulated cabin loudspeaker functional check for the affected group and examine its diagnostic results.", "The selected test directly examines whether the reported group reproduces the fault.", "test_selection"),
     Choice("Visually inspect the accessible loudspeaker grilles and treat normal appearance as proof of output.", "External appearance cannot confirm whether audio is being delivered.", "verification"),
     Choice("Compare crew PA microphone selection with a previous flight before attempting a zone-specific test.", "The observation is indirect and cannot establish which cabin speaker outputs are affected.", "scope"),
     Choice("Schedule the speakers for replacement on the strength of the written complaint alone.", "The complaint is a starting point; the active condition still requires controlled confirmation.", "premature_replacement"),
     Choice("Check output in a different cabin speaker group and infer the affected group has the same response.", "A comparison group cannot replace testing the reported equipment.", "assumption"),
    )),
 "branch": (
    "The simulated functional check confirms silence in the reported speaker pair, but the fault summary gives no component-specific message. Which approach best uses that evidence?",
    (
     Choice("Choose a decoder-specific branch even though the simulated decoder monitor has no corresponding indication.", "That selects a component without a matching diagnostic basis.", "assumption"),
     Choice("Classify the fault as intermittent because no matching message was recorded.", "No recorded message does not overturn a reproducible failed functional test.", "assumption"),
     Choice("Continue a symptom-led investigation of the affected speaker group, using the confirmed functional result.", "The reproducible zone-specific symptom is the most reliable starting point in this exercise.", "result_interpretation"),
     Choice("Recommend an upstream interface replacement solely because fault logging is inconclusive.", "Inconclusive messages do not establish that the upstream interface has failed.", "premature_replacement"),
     Choice("Run every cabin communication check without defining which result would discriminate among causes.", "Broad checks may add data, but they are less informative without a targeted hypothesis.", "scope"),
     Choice("Wait for a second occurrence before investigating, despite a reproduced failure in the current test.", "The problem is already reproducible in the synthetic exercise.", "verification"),
    )),
 "speaker": (
    "With a confirmed small-group symptom and no decisive fault message, which controlled comparison best tests an end-component explanation first?",
    (
     Choice("Begin with the upstream interface without first checking whether the affected end loads are contributing to the symptom.", "That skips a useful first discrimination between the local speakers and the upstream path.", "test_selection"),
     Choice("Inspect general cabin audio settings, then close the diagnosis if other zones operate normally.", "Healthy neighbouring zones do not prove that the affected local speakers are healthy.", "assumption"),
     Choice("Assess the affected loudspeakers in the simulation, compare the result, and repeat the targeted functional check.", "The end components are tested first, and the outcome informs the next branch.", "test_selection"),
     Choice("Record a replacement as successful without repeating the same functional check used for confirmation.", "A component change alone cannot demonstrate that the symptom has cleared.", "verification"),
     Choice("Interpret normal overall CIDS self-monitoring as enough to rule out all local speaker faults.", "System-level monitoring does not necessarily exclude a local output issue.", "assumption"),
     Choice("Replace both the speakers and the upstream interface together to maximise the chance of restoring output.", "Changing multiple suspected elements prevents attribution of the outcome.", "scope"),
    )),
 "upstream": (
    "The speaker-level check found no isolated end-component defect and the no-audio symptom persists. What comparison most usefully narrows the remaining possibilities?",
    (
     Choice("Repeat the end-component assessment without identifying any reason its prior simulated result could be invalid.", "A repeat with no new hypothesis does not narrow the fault.", "repetition"),
     Choice("Conclude that both loudspeakers must still be faulty because they remain silent.", "Persistent silence does not override the negative end-component finding.", "assumption"),
     Choice("Declare the entire cabin communication system faulty instead of checking the group-level signal path.", "The affected area is smaller than the whole cabin communication system.", "scope"),
     Choice("Assess the associated upstream group-audio interface under a controlled synthetic comparison, then repeat the targeted check.", "This tests the next suspected source without changing several variables at once.", "test_selection"),
     Choice("Inspect the common PA source even though unaffected cabin groups produce normal simulated audio.", "The evidence favours a local signal path rather than a shared source problem.", "result_interpretation"),
     Choice("Replace both the interface and its connecting harness in one exercise step.", "Multiple simultaneous changes would obscure which hypothesis was actually supported.", "premature_replacement"),
    )),
 "wiring": (
    "The loudspeakers and simulated upstream interface each passed their separate checks, but the same speaker group remains silent. Which hypothesis should be tested next?",
    (
     Choice("Repeat the interface evaluation and disregard the prior successful interface result.", "The earlier result should inform the next diagnostic hypothesis.", "repetition"),
     Choice("Check the local signal/interconnection integrity between the confirmed serviceable elements in the synthetic circuit.", "After the two end elements are screened, the interconnection is the remaining discriminating hypothesis.", "test_selection"),
     Choice("Replace the complete group wiring assembly without obtaining any interconnection result.", "Replacement before an integrity finding is not justified by the available evidence.", "premature_replacement"),
     Choice("Treat normal output in a neighbouring cabin group as proof that this group is now serviceable.", "The fault remains present in the specifically reported group.", "assumption"),
     Choice("Run an aircraft-wide audio check instead of assessing the isolated path between the affected elements.", "A broad check adds limited localisation value after the local observations.", "scope"),
     Choice("Replace the end speakers again even though their earlier simulated evaluation was satisfactory.", "Repeating a rejected hypothesis without new evidence is inefficient.", "repetition"),
    )),
 "closeup": (
    "The synthetic interconnection fault has been corrected and the affected speakers now produce audio. Which evidence would best justify closing this training case?",
    (
     Choice("Rely on the successful correction alone and assume all audio operating conditions have been verified.", "A corrective action is not the same as verifying the original failure mode.", "verification"),
     Choice("Use the normal status of adjacent cabin groups instead of repeating the affected group's check.", "Neighbouring groups do not demonstrate that the reported speakers have recovered.", "verification"),
     Choice("Close the record as soon as the simulated monitor stops showing an anomaly.", "The symptom must be confirmed resolved rather than relying only on a monitor indication.", "assumption"),
     Choice("Repeat the targeted simulated audio functional check, document the evidence, and complete training close-up.", "This verifies the original symptom has cleared and preserves the diagnostic record.", "verification"),
     Choice("Delay functional verification until a later training session because output was briefly audible.", "A brief observation does not substitute for a controlled repeat check.", "verification"),
     Choice("Repeat unrelated cabin audio checks while omitting the original affected-group result.", "Confirmation should explicitly revisit the reported failure condition.", "scope"),
    )),
}

for _stage_id, (_prompt, _choices) in _REFINED.items():
    _old = SCENARIO[_stage_id]
    SCENARIO[_stage_id] = Stage(_old.title, _prompt, _choices, _old.correct, _old.observation, _old.next_stage)

ORDER = list(SCENARIO)


def score_for_stage(error_count: int) -> int:
    """10 starting points per stage, minus 2 per wrong selection, floor zero."""
    return max(0, 10 - 2 * max(0, error_count))


def evaluate(stage_key: str, choice_index: int) -> dict:
    if stage_key not in SCENARIO:
        raise KeyError("Unknown stage")
    stage = SCENARIO[stage_key]
    if choice_index not in range(len(stage.choices)):
        raise ValueError("Invalid choice")
    choice = stage.choices[choice_index]
    return {"correct": choice_index == stage.correct, "feedback": choice.feedback,
            "category": choice.category, "observation": stage.observation if choice_index == stage.correct else None,
            "next_stage": stage.next_stage if choice_index == stage.correct else stage_key}


def summary(history: list[dict]) -> dict:
    mistakes: Dict[str, int] = {}
    wrong_by_stage: Dict[str, int] = {}
    for item in history:
        if not item["correct"]:
            mistakes[item["category"]] = mistakes.get(item["category"], 0) + 1
            wrong_by_stage[item["stage"]] = wrong_by_stage.get(item["stage"], 0) + 1
    completed = {item["stage"] for item in history if item["correct"]}
    return {"score": sum(score_for_stage(wrong_by_stage.get(stage, 0)) for stage in completed),
            "max_score": len(SCENARIO) * 10, "mistakes": mistakes,
            "total_errors": sum(mistakes.values()), "completed": len(completed),
            "total_stages": len(SCENARIO)}
