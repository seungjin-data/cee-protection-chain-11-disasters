# Operational conversion of hazard information into human protective action across 11 major disasters — research data and code, version 1.1.0

This repository accompanies the revised manuscript COMMSENV-26-5776 submitted to *Communications Earth & Environment*. Version 1.1.0 adds, to the files deposited with the submitted manuscript (version 1.0.0), the corrected data, the independent re-coding, and code that reproduces every count, table, agreement statistic, descriptive check and figure reported in the revised manuscript and Supplementary Information.

- Version 1.0.0 (submitted manuscript): https://doi.org/10.5281/zenodo.22226107 — preserved unchanged; its data files are also included here, byte for byte, in `data/frozen_v1.0.0/`.
- All versions (concept DOI): https://doi.org/10.5281/zenodo.22226106
- Version 1.1.0: the version DOI is assigned by Zenodo when this version is published.

## What the code does and does not do

The analysis is an evidence-based classification. Stage classifications, execution states, discontinuity assignments, mobilisation states, the Table 2 cell attributions and the pre-impact evidence judgements were made by the author against the frozen codebook (`codebook/`) from official documents, and are stored as coded data in `data/`. The code reads these coded files. It counts classifications, checks the files for consistency, calculates inter-coder agreement (Cohen's and Fleiss' kappa) and the descriptive checks, assembles Tables 1 and 2, and draws Figures 1-4. It does not read, search or classify any official document, and it does not generate the classifications. No predictive modelling, statistical model fitting, significance testing or causal-effect estimation is performed.

## How to run

Requirements: Python 3.13 (tested with 3.13.18), the packages in `requirements.txt` (every package pinned, including the packages required by matplotlib), and, for the pixel comparison of the figures, `pdftoppm` (Poppler). The figures use the Liberation Sans font (metric-compatible with Arial), version 2.1.5, taken from the font files deposited in `fonts/` rather than from the machine (`scripts/figures/repo_fonts.py`). With these font files and the pinned matplotlib 3.11.2 wheel (which contains FreeType 2.14.3), Figures 1-4 are redrawn with the same appearance as the deposited files; whether their files are also identical byte for byte depends on the platform (see Levels of reproducibility). Step 12 prints the font files, matplotlib and FreeType versions used and states whether they match those of the deposited figures. An older matplotlib with another FreeType version (for example 3.10 or 3.9, with FreeType 2.6.1) rasterises the glyphs differently; step 12 then fails because the appearance differs.

```
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python3 scripts/run_all.py
```

Tables 1 and 2 as Word, PDF and 600 dpi raster files are made by a separate script, after `run_all.py`, because it also needs LibreOffice:

```
pip install -r requirements-tables.txt
python3 scripts/tables/build_tables.py
```

`build_tables.py` writes `tables/Table1.docx` and `Table2.docx` from `tables/Table1_reproduced.csv` and `Table2_reproduced.csv` (`scripts/tables/make_tables.py`), converts them to PDF with LibreOffice, removes the creation date and the random document identifier from the PDF (`scripts/tables/pdf_tables.py`) and renders 600 dpi RGB PNG and TIFF files with `pdftoppm`. The Word files are identical on every run; the deposited PDF and raster files were made with LibreOffice 24.2.7.2 and pdftoppm 24.02.0, and other versions may lay them out differently.

### Levels of reproducibility

- Analysis results. The counts, agreement statistics, reproduced tables and every value checked against the manuscript (`results/`, `tables/Table1_reproduced.csv`, `tables/Table2_reproduced.csv`) are the same on any platform; steps 1-11 and 13 fail if any differs.
- Visual reproducibility of the figures. Step 12 rasterises the redrawn and the reference PDFs at 150 dpi with `pdftoppm` and fails if any pixel differs by more than 32 grey levels or a page size differs (`results/s10_figure_comparison.csv`). With the pinned packages and the font files in `fonts/`, no pixel differs.
- File bytes. SVG files (uncompressed text) and TIFF files (LZW) have been reproduced byte for byte on the platforms tested. PDF and PNG files contain deflate-compressed data. In one independent run with the pinned packages, the PDF and PNG files of Figures 1-4 differed in their bytes from the deposited files while the 150 dpi comparison showed no differing pixel and the SVG and TIFF files were identical. A different deflate implementation in the Python or Pillow build is a likely explanation but has not been confirmed. Step 12 therefore compares the files present in `figures/` before the run with the redrawn files at the level of content (`scripts/figures/compare_figure_files.py`; `results/s10_figure_files.csv`): identical bytes pass; different bytes pass only if the decoded RGB pixels (PNG, TIFF) or all PDF objects with their decompressed streams are identical, and are reported as such; any other difference, or a missing file, makes the step fail. The same distinction applies to the PNG files of Tables 1 and 2 made by `build_tables.py`.
- Run log and checksums. `results/run_log.txt` begins with the time of the run, and `results/s10_figure_files.csv` lists the checksums of the figure files found, so their checksums change from run to run or between platforms. `SHA256SUMS.txt` lists the files as deposited; checked after a run, it reports these files and any figure or table file whose bytes, but not content, differ.

`run_all.py` runs the steps below in order, writes their outputs to `results/`, `tables/` and `figures/`, writes the log `results/run_log.txt`, and exits with status 0 only if every integrity check passes and every reported value is reproduced. A log of the reference run is in `verification/`.

| Step | Script | Output |
|---|---|---|
| 1 | `s01_integrity.py` | data structure and integrity: files of `data/frozen_v1.0.0` identical to the version 1.0.0 checksums; row and column counts, required columns and permitted values; the same 11 events in every event-level file; 15 event-locality records; 82 Ahr rows; 90 Table 2 cells; 55 stage units in every coder return |
| 2 | `s02_stage_counts.py` | S1-S5 counts by evidence status, as submitted and corrected; the 55 stage cells in total |
| 3 | `s03_table1.py` | `tables/Table1_reproduced.csv`, compared cell by cell with Table 1 of the manuscript |
| 4 | `s04_table2.py` | `tables/Table2_reproduced.csv` (90 cells) and the tally by symbol, compared cell by cell with Table 2 |
| 5 | `s05_preimpact.py` | strict pre-impact judgements, as submitted and corrected |
| 6 | `s06_discontinuities.py` | primary and secondary discontinuity locations; connected chain; no assignment |
| 7-9 | `s07_agreement.py` | Cohen's kappa for each pair of codings, Fleiss' kappa for the three codings, units on which a coder differed from the classification as submitted, and the cause and decision of their examination |
| 10-11 | `s08_leave_one_out.py` | leave-one-event-out check; comparison of the classification as submitted with the corrected classification (Supplementary Tables 6 and 7) |
| 11 | `s09_compare_versions.py` | cell-by-cell comparison of version 1.0.0 with version 1.1.0 for the five analytical files |
| 12 | `s10_figures.py` | Figures 1-4 in `figures/`; fails if a figure file is missing, if the appearance differs from the figure files of the revision in `verification/reference_figures/` at 150 dpi, or if a file differs in content (not only in compression) from the file present before the run. Run by `run_all.py` in verification mode, which requires the 16 deposited figure files and compares all 16; `python scripts/s10_figures.py --generate` only draws and checks the appearance, and reports that no file-level comparison was made |
| 13 | `s11_check_reported_values.py` | comparison of the computed results with the values reported in the manuscript (`verification/expected_values.json`) |

## Contents

### data/frozen_v1.0.0/
The ten data files of version 1.0.0, unchanged, with its checksum list: the data files 01 to 05 as submitted with the original manuscript and the display derivatives of version 1.0.0. They are the classification as submitted, against which the independent coders were compared. The Supplementary Data 1-5 of the revised manuscript are the corrected files of version 1.1.0 (below).

### Supplementary Data 1-5 of the revised manuscript

| Supplementary Data | File |
|---|---|
| 1 | `data/revised_v1.1.0/01_mobilisation_matrix_v1.1.0.csv` |
| 2 | `data/revised_v1.1.0/02_human_protection_audit_v1.1.0.csv` |
| 3 | `data/revised_v1.1.0/03_ahr_evidence_matrix_v1.1.0.csv` |
| 4 | `data/revised_v1.1.0/04_protection_chain_matrix_v1.1.0.csv` |
| 5 | `data/source_registry/05_source_registry_v1.1.0.csv` |

### data/revised_v1.1.0/
- `01_mobilisation_matrix_v1.1.0.csv` — locality-specific institutional mobilisation (15 event-locality records, six operational states).
- `02_human_protection_audit_v1.1.0.csv` — human action and pre-impact exposure evidence for the 11 events.
- `03_ahr_evidence_matrix_v1.1.0.csv` — the 82-row Ahr evidence matrix in the frozen 14-field schema.
- `04_protection_chain_matrix_v1.1.0.csv` — the event-level S1-S5 conversion matrix with the four corrections made after the examination of the coders' differences.
- `table2_cell_attribution_v1.1.0.csv` — the symbol of each of the 90 cells of Table 2 with the basis of its attribution.
- `display_labels_v1.1.0.csv` — event, hazard and break labels used in Table 1.
- `data_change_log_v1.1.0.csv` — every changed cell of files 01 to 04 (273 entries), with its version 1.0.0 value, its version 1.1.0 value, the type of change (editorial, source correction, identifier change, derived-value correction or classification change) and its basis. Applying the log to the version 1.0.0 files reproduces files 01 to 04 of version 1.1.0 exactly; this is checked by step 1.

All differences from version 1.0.0, cell by cell, are written by step 11 to `results/s09_changes_v1.0.0_to_v1.1.0.csv`.

### data/source_registry/
- `05_source_registry_v1.1.0.csv` — source registry used in the revision (241 rows; 69 event-source entries for 68 documents).
- `05a_source_id_aliases_v1.1.0.csv` — source identifiers that denote the same document (GSTA-KO-20251027 = DE-GSTA-20251027).
- `05b_source_registry_corrections_v1.1.0.csv` — corrections made to the registry after its first assembly for the revision, with the version 1.0.0 value, the value before the correction and the basis: 22 classification cells in which the value recorded with the source at submission is kept and marked 'As submitted' and the final classification of the revision is stated with its source; five cells whose wording described work still to be done, replaced by a statement of what was examined or recorded; and one row removed as an exact duplicate (two version 1.0.0 rows whose sources were both replaced by the same Senate record).

### data/independent_coding/
The four coding sheets of each return of the two independent coders (first return of Coder B, final return of Coder B, first return and supplement of Coder C) and the blank instrument with the unit list, exported cell by cell. The independence attestations, the coders' names and other personal data are not included. Also included: the mapping rule fixed before agreement was calculated, the crosswalk of the original categories, and the record of the examination of the 25 differing units (Supplementary Table 4). The coding instructions and operational manual of each coding instrument are exported cell by cell from its sheets README, Coder_Instructions, Definitions and Operational_manual: `instrument_coder_B_v1.0_instructions_and_manual.csv` (Coder B, workbook v1.0 of 4 Dec 2026; identical in the distributed blank workbook and in the first and final returns) and `instrument_coder_C_v2.0_instructions_and_manual.csv` (Coder C, instrument v2.0; taken from the first return and identical in the supplement; the blank workbook as distributed to Coder C is not held). The two instruments differ in their instructions on access to the sources and in three cells of the operational manual; `INSTRUMENT_VERSIONS.md` sets out the versions, the provenance of each export and the differences. The 11 evidence dossiers issued to Coder B are deposited unchanged, as in the confirmed re-issue of 4 December 2026, in `coder_B_distributed_material/`, with `README_CODER_MATERIAL.md` describing their content, the checksums and the material issued that is not deposited; the material issued to Coder C is documented from the coder's returns. The coders agreed to the publication of their anonymised coding data; their names, signatures, contact details and independence attestations are not included.

### codebook/
The frozen codebook (version 1.0, frozen 29 August 2026) in its original language, and an English rendering of it, line by line (`CODEBOOK_v1.0_English_rendering.md`). Where the two differ, the original is authoritative.

### tables/, figures/, results/
Outputs of the code. `figures/` holds Figures 1-4 (PDF, SVG and 600 dpi PNG and TIFF) and `tables/` Tables 1 and 2 (Word, PDF and 600 dpi PNG and TIFF) as submitted with the revised manuscript. `tables/reference/` holds the text of Tables 1 and 2 of the manuscript and of Supplementary Tables 1B, 3, 6 and 7, used only for comparison.

### verification/
Reported values used by step 13, the figure files of the revision used by step 12, and the log of the reference run. `verification/tables/` holds the cell-by-cell check of Tables 1 and 2 against the manuscript, the reproduced tables, Supplementary Tables 8 and 9 and Supplementary Data 1 and 4, and the check of the table files (titles, notes, column widths, PDF text, rasters). `verification/supplementary_data/` holds the check of Supplementary Data 1-5 against the statements and tables of the manuscript and the Supplementary Information, against each other and against version 1.0.0 with the change log. These scripts read the manuscript and Supplementary Information files, which are not part of this repository; their outputs are included.

### fonts/
Liberation Sans 2.1.5 (regular, bold, italic, bold italic), used to draw Figures 1-4, with its licence (`LICENSE-OFL-1.1.txt`).

### docs/
Supplementary Table 10 (definitions) and the workbook of the evidence for each definition.

## Licences

Data and documentation: Creative Commons Attribution 4.0 International (CC BY 4.0), `LICENSE-CC-BY-4.0.txt`. Code in `scripts/` and `codebook/make_english_rendering.py`: MIT licence, `LICENSE-MIT.txt`. Font files in `fonts/`: SIL Open Font License 1.1, `fonts/LICENSE-OFL-1.1.txt`.

## How to cite

Cite the article and the version of this dataset that you used. Citation metadata: `CITATION.cff`.
