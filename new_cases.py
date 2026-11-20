"""Two independent, fictional A320 avionics investigation scenarios.

These cases are inspired by general ATA-system failure families in user-supplied
reference documents. Every observation below is invented for training and is NOT
an Airbus TSM, AMM or BITE procedure/result. Do not use on an actual aircraft.
"""
from __future__ import annotations

CASES = {
    'S003': {
        'id': 'S003',
        'name': 'GPS PRIMARY LOST displayed on the ND',
        'ata_chapter': '34',
        'report': (
            'During a simulated ground maintenance session, a navigation display shows '
            'GPS PRIMARY LOST. A maintenance technician is asked to establish whether '
            'a receiver fault, loss of reception, source-configuration issue, or navigation '
            'data problem best explains the indication. The underlying cause is not disclosed.'
        ),
        'cause': 'GPS source not selected in the simulated navigation-source configuration',
        'simulated_outcome': (
            'The fictional case was caused by an unselected GPS navigation source. '
            'The synthetic receiver health data, reception conditions and IR drift were '
            'normal. After the simulated source-configuration correction, the training '
            'display indicated that GPS primary position was available again. '
            'This is not evidence of an actual aircraft fault or maintenance action.'
        ),
        'checks': [
            ('source', 'Review the simulated navigation-source selection status',
             'The synthetic selection page shows the GPS source as NOT SELECTED, while alternate navigation sources remain enabled.',
             'The navigation-source selection state is a strong candidate; a healthy GPS signal may be excluded by configuration.', 14, 'relevant'),
            ('health', 'Review the synthetic receiver health summary',
             'Both fictional GPS receiver channels report a serviceable monitoring status, with no persistent equipment failure indication.',
             'The available evidence does not point to failed receiver hardware.', 9, 'relevant'),
            ('maintenance', 'Check the simulated post-flight maintenance summary',
             'No related receiver-failure maintenance message is recorded in this training dataset.',
             'Absence of a related message is supporting evidence, not absolute proof of serviceability.', 5, 'relevant'),
            ('signal', 'Assess synthetic satellite reception and position availability',
             'The training record indicates stable satellite reception and an independently available GPS position.',
             'Environmental signal loss is less likely in this synthetic case.', 5, 'relevant'),
            ('drift', 'Compare simulated inertial-position consistency and drift indicators',
             'Inertial position consistency is within the fictional exercise tolerance; no excessive IR drift is recorded.',
             'This makes excessive inertial drift a less persuasive explanation for the message.', 4, 'relevant'),
            ('display', 'Compare the indication on two simulated flight-deck displays',
             'Both displays show the same GPS PRIMARY LOST status during the reported event.',
             'This does not by itself isolate a receiver, display or selection problem.', 0, 'supporting'),
            ('history', 'Examine the synthetic recent navigation configuration history',
             'The training configuration log shows that a navigation-source selection was changed before the message appeared.',
             'The timing makes a configuration issue worth investigating, but correlation alone does not establish cause.', 0, 'supporting'),
            ('reboot', 'Request a generic navigation reset without reviewing the evidence',
             'The fictional message remains present; the reset yields no new diagnostic evidence.',
             'A generic reset is a low-value step when a specific configuration anomaly may explain the indication.', 0, 'low_value'),
            ('replacement', 'Recommend replacing both GPS receivers immediately',
             'The simulation records an unsupported hardware replacement recommendation; no equipment is changed.',
             'Premature replacement is not justified without fault-isolation evidence.', 0, 'premature'),
        ],
        'diagnoses': [
            'MMR/GPS receiver hardware failure',
            'Inadequate GPS satellite reception in the local environment',
            'Excessive inertial-reference position drift',
            'Navigation-display computing fault',
            'GPS source not selected in the simulated navigation-source configuration',
            'Incorrect crew audio-source selection',
        ],
    },
    'S004': {
        'id': 'S004',
        'name': 'Fault of the IR Alignment (Automatic)',
        'ata_chapter': '34',
        'report': (
            'On a fictional A320 training aircraft, automatic inertial-reference '
            'alignment cannot be completed as expected. Determine whether the '
            'problem is associated with individual inertial-reference equipment, '
            'alignment conditions, navigation position data, or an input signal. '
            'No failed component is identified in the initial report.'
        ),
        'cause': 'Simulated ADIRU 2 internal inertial-reference fault',
        'simulated_outcome': (
            'In this synthetic case, ADIRU 2 was modelled with an internal inertial-reference '
            'fault. Repeated fictional alignment results and independent equipment monitoring '
            'both isolated the anomaly to channel 2; GPS reference consistency, stationary '
            'conditions and alignment-select input status did not indicate a common cause. '
            'The report is a training outcome, not a valid diagnosis on a real aircraft.'
        ),
        'checks': [
            ('alignment', 'Review an independently simulated alignment outcome for IR 1, 2 and 3',
             'IR 1 and IR 3 complete alignment; IR 2 remains unsuccessful on repeated controlled trials in the training dataset.',
             'The anomaly is restricted to one inertial-reference channel, supporting a channel-specific investigation.', 10, 'relevant'),
            ('monitor', 'Inspect the synthetic inertial-reference self-monitoring summary',
             'The fictional status record associates an internal inertial-reference anomaly with channel 2; channels 1 and 3 remain nominal.',
             'An independent channel-specific status indication strengthens the case for an ADIRU 2 defect.', 12, 'relevant'),
            ('gps', 'Compare training GPS position consistency with the known simulated stand position',
             'The simulated GPS position is consistent with the known stand reference; no contradictory position input is observed.',
             'An erroneous common GPS position feed is less likely in this case.', 5, 'relevant'),
            ('motion', 'Review whether movement or alignment-environment warnings were present',
             'The fictional aircraft remained stationary and no excess-motion indication is recorded.',
             'Unexpected movement does not explain the isolated failure in the synthetic record.', 4, 'relevant'),
            ('wiring', 'Review the simulated enhanced-alignment selection input status',
             'The exercise data show a consistent alignment-select input across all three channels.',
             'A common alignment-select input fault is not supported by these observations.', 4, 'relevant'),
            ('warning', 'Compare simulated crew warnings and alignment indications by channel',
             'The training indications identify the alignment anomaly on IR 2, without comparable indications on IR 1 or IR 3.',
             'This reinforces the localisation but should not be treated as sufficient proof on its own.', 0, 'supporting'),
            ('gps_message', 'Review the fictional navigation display for GPS PRIMARY LOST',
             'The GPS PRIMARY LOST message is absent in this training record.',
             'This helps distinguish the case from a separate navigation-source scenario.', 0, 'supporting'),
            ('power', 'Review simulated electrical supply status to the inertial-reference system',
             'The training power-state record is nominal for all three inertial-reference channels.',
             'A shared supply disturbance is not suggested, but this observation is not decisive.', 0, 'supporting'),
            ('reset', 'Request an undirected general reset without reviewing channel evidence',
             'No change occurs in the simulated alignment result; the action provides little additional information.',
             'A generic reset does not replace a systematic comparison of the three channels.', 0, 'low_value'),
            ('replace_all', 'Recommend immediate replacement of all three ADIRUs',
             'No replacement occurs in the simulation. The proposed action has no channel-specific justification.',
             'Replacing multiple units without discriminating evidence is an inefficient diagnostic recommendation.', 0, 'premature'),
        ],
        'diagnoses': [
            'Simulated ADIRU 1 internal inertial-reference fault',
            'Simulated ADIRU 2 internal inertial-reference fault',
            'Simulated ADIRU 3 internal inertial-reference fault',
            'Inconsistent GPS position input used during alignment',
            'Aircraft movement or unstable alignment conditions',
            'Common enhanced-alignment selection input defect',
        ],
    },
}
