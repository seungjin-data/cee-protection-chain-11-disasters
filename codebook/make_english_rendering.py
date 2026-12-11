"""Writes codebook/CODEBOOK_v1.0_English_rendering.md: an English rendering, line by line, of the frozen codebook
(codebook/CODEBOOK_v1.0_FROZEN_original_Korean.md, frozen 29 August 2026). Sections 3-9 are taken from
codebook_v1.0_sections_3-9_English_lines.csv; the header and sections 0-2 and 10-13 are rendered below.
Value names, identifiers and rules are unchanged; where the two differ, the original file is authoritative.
Usage: python3 codebook/make_english_rendering.py"""
import csv, os, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, 'CODEBOOK_v1.0_FROZEN_original_Korean.md')
HEAD = ['# Codebook v1.0 — FROZEN (English rendering)', '',
        'Climate Prediction-to-Protection Gap', 'Freeze date: 2026-08-29',
        'Status: FROZEN. Any change requires the procedure in §9. [The change procedure is section 12 of this file; "§9" is the reference as written in the frozen original.]', '',
        f'English rendering of the frozen original (SHA-256 {hashlib.sha256(open(ORIG, "rb").read()).hexdigest()}). The original file is authoritative.', '']
S0_2 = ['## 0. Metadata rules', '',
        '- The event time zone is fixed in the event metadata. AHR2021 = Europe/Berlin.',
        '- All times are recorded in the local time of the event. Conversion to UTC is done in code at the analysis stage.',
        '- Raw facts and derived variables are kept separate. Derived values are not entered in the CSV.', '',
        '## 1. Unit of analysis', '',
        '    main unit            Country × Major Disaster Event',
        '    mechanism sub-unit   event × zone / population segment', '',
        'A sub-unit is created only when combining it with the higher-level unit would distort the judgement because of one of the following three:', '',
        '1. a difference in mobility constraint', '2. a difference in warning', '3. a difference in protective action', '',
        'Not every facility or village is made a row.', '',
        'Sub-units fixed for AHR2021:', '',
        '    KREIS               district-level administration and warning (higher-level context)',
        '    SINZIG_GEN          general residents of Sinzig                 <- comparison 1',
        '    LEBENSHILFE         Lebenshilfe residents with mobility constraints  <- comparison 2',
        '    BADBODENDORF_CARE   corroboration only. No extended collection',
        '    BNA                 corroboration only',
        '    EVENT               event-level judgement', '',
        '## 2. Required columns (14)', '',
        '    event_id', '    sub_unit', '    variable', '    value', '    time_start', '    time_end', '    time_precision',
        '    evidence_status', '    execution_state', '    actionability_scope', '    directive_strength', '    source_id', '    source_section', '    exact_basis', '',
        'Every row must be traceable back through the columns above.', '']
S10_13 = ['## 10. CORE eligibility', '',
          'For an event to remain CORE, both of the following are required:', '',
          '    (1) actual human action evidence', '    (2) casualty-independent exposure evidence', '',
          'If either is not secured in its essentials, the event is immediately downgraded from CORE to MECHANISM CASE.', '',
          '## 11. Search stopping rule', '',
          'For one variable, at most three high-quality routes are checked. Priority:', '',
          '    1  official investigation material of government, prosecutors and inquiry committees',
          '    2  official chronologies of disaster agencies and local governments; official scientific and monitoring agencies',
          '    3  peer-reviewed reconstruction', '',
          'If nothing is found in three routes, the variable is immediately fixed as UNRESOLVED and the work moves on. News is used only to supplement missing timestamps.', '',
          '## 12. Change procedure', '',
          'To change a definition after the FREEZE, all of the following are done:', '',
          '1. preserve the existing version file', '2. record the reason for the change', '3. state whether all existing events need to be re-coded', '',
          'Definitions are not revised after the fact so that the data produce a good result.',
          'Definitions are not changed after seeing the Blatten or Osong results.', '',
          '## 13. Source registry', '',
          '    GSTA-KO-20251027',
          '      Generalstaatsanwaltschaft Koblenz, "Verfahrenskomplex Ahrflut",',
          '      published 2025-10-27, decisions (Verfügungen) 2025-10-15',
          '      https://gstko.justiz.rlp.de/presse-aktuelles/detail-1/verfahrenskomplex-ahrflut',
          '      Tier L1. The full final report (Abschlussbericht) is stated to be non-public.',
          '      Section notation: III / IV.1 / IV.3 / IV.4.a / IV.4.b / IV.4.c / IV.4.d / V / VI / VII', '',
          '    KVAW-LAGE-20210714-2315',
          '      Kreisverwaltung Ahrweiler, Update Lagebericht "Starkregen und Hochwasser',
          '      an der Ahr", as of 2021-07-14 23:15',
          '      https://kreis-ahrweiler.de/update-lagebericht-starkregen-und-hochwasser-an-der-ahr/',
          '      Tier L1 (situation report of the competent administrative authority itself)', '',
          'Note added in version 1.1.0 of the repository (not part of the frozen text): GSTA-KO-20251027 is the same document as',
          'DE-GSTA-20251027 in the source registry (data/source_registry/05a_source_id_aliases_v1.1.0.csv).']
lines = list(csv.DictReader(open(os.path.join(HERE, 'codebook_v1.0_sections_3-9_English_lines.csv'), encoding='utf-8')))
mid = []; cur = None
for r in lines:
    if r['section'] != cur:
        cur = r['section']; mid += ['', '## ' + r['english'].strip(), '']
    else:
        t = r['english']; mid.append(('    ' + t) if t.startswith(' ') or '  ' in t.strip() else t)
open(os.path.join(HERE, 'CODEBOOK_v1.0_English_rendering.md'), 'w', encoding='utf-8').write('\n'.join(HEAD + S0_2 + mid + [''] + S10_13) + '\n')
print('written', len(HEAD + S0_2 + mid + S10_13), 'lines')
