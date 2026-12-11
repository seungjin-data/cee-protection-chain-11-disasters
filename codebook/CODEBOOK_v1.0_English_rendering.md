# Codebook v1.0 — FROZEN (English rendering)

Climate Prediction-to-Protection Gap
Freeze date: 2026-08-29
Status: FROZEN. Any change requires the procedure in §9. [The change procedure is section 12 of this file; "§9" is the reference as written in the frozen original.]

English rendering of the frozen original (SHA-256 b8edbf876ff1a4e46f046dd61688a60bf3a973ad30f2a742198874660e1e37df). The original file is authoritative.

## 0. Metadata rules

- The event time zone is fixed in the event metadata. AHR2021 = Europe/Berlin.
- All times are recorded in the local time of the event. Conversion to UTC is done in code at the analysis stage.
- Raw facts and derived variables are kept separate. Derived values are not entered in the CSV.

## 1. Unit of analysis

    main unit            Country × Major Disaster Event
    mechanism sub-unit   event × zone / population segment

A sub-unit is created only when combining it with the higher-level unit would distort the judgement because of one of the following three:

1. a difference in mobility constraint
2. a difference in warning
3. a difference in protective action

Not every facility or village is made a row.

Sub-units fixed for AHR2021:

    KREIS               district-level administration and warning (higher-level context)
    SINZIG_GEN          general residents of Sinzig                 <- comparison 1
    LEBENSHILFE         Lebenshilfe residents with mobility constraints  <- comparison 2
    BADBODENDORF_CARE   corroboration only. No extended collection
    BNA                 corroboration only
    EVENT               event-level judgement

## 2. Required columns (14)

    event_id
    sub_unit
    variable
    value
    time_start
    time_end
    time_precision
    evidence_status
    execution_state
    actionability_scope
    directive_strength
    source_id
    source_section
    exact_basis

Every row must be traceable back through the columns above.


## 3. evidence_status — three permitted values

    OBSERVED     the action or state is confirmed in official material
    VERIFIED_0   a complete observation window and official material confirm that the action did not take place
    UNRESOLVED   cannot be determined from the present material
Rules:
- PROVISIONAL is not used as an evidence_status. Estimates are handled as derived values at the analysis stage.
- not observed ≠ no action. UNRESOLVED is not coded as 0.
- Non-conversion is not claimed without a closed observation window.
- Provenance is also recorded for UNRESOLVED. Fill source_id and source_section or search_scope, and state in exact_basis what was checked. This is not changed to VERIFIED_0.

## 4. Time fields

time_start
    time_end        only for intervals
    time_precision  one of the six values below
time_precision:
    EXACT        minute stated
    WINDOW       interval with stated start and end
    APPROXIMATE  approximate expression such as about / gegen / etwa
    DATE_ONLY    date only
    ORDER_ONLY   no time; only the order is established
    UNKNOWN      no time information

## 5. Three separate information times

Not merged into one timestamp.
    T_source     time the forecasting or monitoring body produced the information
    T_authority  time the responsible administrative or executing body received the information
    T_public     time the information actually reached residents
Distinguished by a prefix of the variable name, e.g. `T_public_warning_loudspeaker`.

## 6. execution_state — separate from evidence_status

Applied only to Protective Action and Human Action rows.
    PLANNED       included in a plan
    INITIATED     start of execution confirmed
    PARTIAL       executed for part of the targets only
    COMPLETED     completion of execution confirmed
    NOT_EXECUTED  confirmed as not executed
    UNRESOLVED    whether executed cannot be determined
A single value `PLANNED_NOT_EXECUTED` is not used. The fact of planning and the fact of execution are recorded in separate rows.

## 7. Actionability — ordinal tiers not used

Coded on two axes.
actionability_scope:
RISK_INFORMATION
PROPERTY_PROTECTION
HUMAN_RISK_AVOIDANCE
VERTICAL_RELOCATION
EVACUATION_PREPARATION
HORIZONTAL_EVACUATION
ACCESS_PREVENTION
MIXED
UNRESOLVED
directive_strength:
INFORMATION
ADVISORY
RECOMMENDATION
ORDER
UNRESOLVED
Rules:
- A confirmed warning timestamp is not automatically coded as the actionable information time.
- If the content of the information is unclear, actionability_scope = UNRESOLVED, and the corresponding L_actionable is also UNRESOLVED.
- No ordinal grades such as T1/T2/T3/T4 are created.

## 8. Protection Opportunity and time values

### 8.1 Separate concepts (four)
    hazard_knowledge          was this type of hazard scientifically known
    event_predictability      could this specific event be detected or predicted in advance
    magnitude_predictability  could its magnitude, speed and spatial extent be anticipated
    actionable_window         after the information, was there time to carry out the protective action
event_predictability is not coded YES merely because the hazard class was known.
### 8.2 Protection Opportunity, two levels
Structural Protection Opportunity
      awareness of the hazard type / identification of hazard areas / monitoring·forecasting·warning capability /
      existence of legal and administrative protective instruments / structural possibility of movement
Operational Protection Opportunity
      detectability and predictability of this event / degree to which magnitude, speed and extent were known /
      time at which actionable information arose / time to carry out the protective action
An event without Operational Protection Opportunity is not judged a governance failure.
IPCC hard/soft limits are used only as higher-level theoretical background and are not coded directly for individual events.
### 8.3 Raw time inputs (two)
    hazard_onset_time    time the hazard process actually began or started to propagate
    L_required_basis     one of the four levels of the hierarchy below
L_required_basis hierarchy:
    EXACT        time stated in an official AEP / facility plan
    BOUNDED      range established by official drills, comparable actual evacuations or reliable operational records
    QUALITATIVE  an official investigation or verifiable expert judgement states, for the time then available,
                 whether it was possible or impossible
    UNRESOLVED   no basis
Record value / range / source together where possible. No arbitrary estimates.
The RAEP `Planungsgröße 72 h` is a planning value for reception facilities, not the time required for evacuation, and must not be used as L_required.
### 8.4 Derived values (not entered in the CSV)
Generated automatically in Python code.
    L_physical    = impact_time − hazard_onset_time
    L_actionable  = impact_time − first_actionable_information_time
A single L_actionable value is not used. It is derived by protection mode only where needed.
L_actionable_vertical
L_actionable_horizontal
L_actionable_access
Not every item is forced for every event.

## 9. Outcome definitions

    Protective Action     road closure, evacuation order, rail suspension, facility closure, access control, pre-positioning
    Human Action          actual evacuation movement, facility exit, vertical movement
    Exposure Reduction    evidence, independent of casualty data, that people inside the hazard footprint actually
                          decreased before impact
    Exposure Prevention   independent evidence that new entry was actually blocked
Rules:
- The three are not merged. Exposure Prevention is not added to Exposure Reduction.
- A road closure itself is Protective Action = OBSERVED; without evidence of actual blocking of entry, Exposure Prevention = UNRESOLVED.
- Exposure Reduction is not inferred backwards from the number or location of deaths or the scale of damage.
- Issuing a warning is not regarded as actual evacuation or human protection.
Admissible evidence of Exposure Reduction:
actual evacuation count / facility evacuation roster /
shelter registration data + confirmation of area of departure / mobility data /
confirmation of actual movement based on traffic-volume and location data /
records of actual movement of people from hospitals, care homes, schools and similar facilities /
confirmation in an official investigation that "N people completed evacuation from the hazard area"

## 10. CORE eligibility

For an event to remain CORE, both of the following are required:

    (1) actual human action evidence
    (2) casualty-independent exposure evidence

If either is not secured in its essentials, the event is immediately downgraded from CORE to MECHANISM CASE.

## 11. Search stopping rule

For one variable, at most three high-quality routes are checked. Priority:

    1  official investigation material of government, prosecutors and inquiry committees
    2  official chronologies of disaster agencies and local governments; official scientific and monitoring agencies
    3  peer-reviewed reconstruction

If nothing is found in three routes, the variable is immediately fixed as UNRESOLVED and the work moves on. News is used only to supplement missing timestamps.

## 12. Change procedure

To change a definition after the FREEZE, all of the following are done:

1. preserve the existing version file
2. record the reason for the change
3. state whether all existing events need to be re-coded

Definitions are not revised after the fact so that the data produce a good result.
Definitions are not changed after seeing the Blatten or Osong results.

## 13. Source registry

    GSTA-KO-20251027
      Generalstaatsanwaltschaft Koblenz, "Verfahrenskomplex Ahrflut",
      published 2025-10-27, decisions (Verfügungen) 2025-10-15
      https://gstko.justiz.rlp.de/presse-aktuelles/detail-1/verfahrenskomplex-ahrflut
      Tier L1. The full final report (Abschlussbericht) is stated to be non-public.
      Section notation: III / IV.1 / IV.3 / IV.4.a / IV.4.b / IV.4.c / IV.4.d / V / VI / VII

    KVAW-LAGE-20210714-2315
      Kreisverwaltung Ahrweiler, Update Lagebericht "Starkregen und Hochwasser
      an der Ahr", as of 2021-07-14 23:15
      https://kreis-ahrweiler.de/update-lagebericht-starkregen-und-hochwasser-an-der-ahr/
      Tier L1 (situation report of the competent administrative authority itself)

Note added in version 1.1.0 of the repository (not part of the frozen text): GSTA-KO-20251027 is the same document as
DE-GSTA-20251027 in the source registry (data/source_registry/05a_source_id_aliases_v1.1.0.csv).
