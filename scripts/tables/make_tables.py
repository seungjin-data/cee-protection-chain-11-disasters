#!/usr/bin/env python3
"""Tables 1 and 2 of COMMSENV-26-5776 as separate, editable Word files (typesetting tool for the submission).
The cell contents are not entered here: they are read from the repository's reproduced tables, tables/Table1_reproduced.csv
(written by scripts/s03_table1.py from Supplementary Data 4 and the display labels) and tables/Table2_reproduced.csv
(written by scripts/s04_table2.py from the Table 2 cell attribution file). Titles and notes are those of the revised manuscript.
Layout as in the revised manuscript: US Letter landscape, margins 12.7 mm, Arial; title 11 pt bold, table text and note 10 pt;
header row repeated, rows not split across pages; header tint D9EAF7; stage-cell tints of Table 1 as the evidence-status
colours of Fig. 1 (observed D9E8F5, documented non-execution FBE3B8, unresolved ECEFF1); column widths as in the revised manuscript.
The files are written without creation or modification dates, so that they are byte-identical on re-run.
Usage: python3 make_tables.py <repository root> <output directory>"""
import sys, os, csv, io, zipfile, re
from docx import Document
from docx.shared import Pt, Mm, Twips
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

TITLE1 = 'Table 1 Protection chain classification and institutional activation across events'
NOTE1 = ('Stage classifications follow the frozen evidence schema used for Fig. 1, and the cell tints follow the evidence-status colours of '
         'Fig. 1. Partial denotes execution state rather than a separate evidence-status category, and documented non-execution corresponds '
         'to affirmative evidence that the focal action was not executed within the relevant observation window; unresolved denotes that the '
         'available evidence did not permit a determination and does not indicate that the action was not taken. Break and connected-chain '
         'classifications were assigned only where the evidence rules supported a determination. For the Black Summer, S1 is observed for the '
         'regions named in the national seasonal bushfire outlook and not uniformly for the whole season; S4 is observed for the road closures '
         'and directed evacuation documented at Corryong on 31 December 2019, without an established execution state or timing relative to '
         'local fire impact. For Maui, S5 is observed without an established execution state, and the strict pre-impact judgement remains '
         'unresolved. The P1 reference (the named institutional activation or escalation step and its administrative level, analysed '
         'separately from the stages S1-S5 and not assumed to mark the onset of S3) and the analytical role of each event are given with the '
         'complete entries in Supplementary Table 8, in the same event order. BC, British Columbia.')
TITLE2 = 'Table 2 Locality specific decomposition of institutional mobilisation relative to impact'
NOTE2 = ('Institutional mobilisation (P2) is decomposed into six operational states, authority, request, dispatch, arrival, deployment and '
         'field action, across 15 event-locality records representing the 11 disasters. ●, the operational state is documented for this '
         'locality; ●†, a related operational record exists, but its attribution to this locality or agency is not established; ○, the '
         'evidence for the state is unresolved, which does not indicate that the state did not occur. Each state is read on its own, so that '
         'authority does not establish dispatch, arrival does not establish deployment and deployment does not establish field action. An '
         'authority or request is attributed to a locality when it was issued for this event by a jurisdiction that contains the locality and '
         'is not limited to another locality; dispatch, arrival, deployment and field action are attributed only when the record places them '
         'in the locality or the row is defined at the scale of the record. Relation to local impact is given as recorded. Locality-specific '
         'rows are retained where a single event-wide impact reference would distort temporal sequencing. The same mobilisation episode may '
         'therefore appear in more than one locality row. Cell-completion proportions are not interpreted as event-level mobilisation rates. '
         'Times, local impact references and source identifiers are given with the complete entries in Supplementary Table 9, in the same '
         'row order.')
GRID1 = [2020, 2020, 1515, 1515, 1515, 1876, 1515, 2424]          # twips, as in the revised manuscript (total 14400)
GRID2 = [3100, 1150, 1050, 1050, 950, 1250, 1000, 4850]
HEAD = 'D9EAF7'
TINT = {'Observed': 'D9E8F5', 'Observed (partial)': 'D9E8F5', 'Documented non-execution': 'FBE3B8', 'Unresolved': 'ECEFF1'}


def rcsv(p):
    with open(p, encoding='utf-8-sig') as f: return list(csv.reader(f))


def set_cell(cell, text, width, bold=False, fill=None, center=False):
    tcPr = cell._tc.get_or_add_tcPr()
    cell.width = Twips(width)
    if fill:
        shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill); tcPr.append(shd)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = cell.paragraphs[0]; pf = p.paragraph_format
    pf.space_before = Pt(0); pf.space_after = Pt(0); pf.line_spacing = 1.0
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text); r.font.size = Pt(10); r.font.bold = bold; r.font.name = 'Arial'


def build(title, note, rows, grid, centre_cols, tint_cols, path):
    doc = Document()
    st = doc.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(11)
    rpr = st.element.get_or_add_rPr(); rf = rpr.find(qn('w:rFonts'))
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): rf.set(qn(a), 'Arial')
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE; sec.page_width = Twips(15840); sec.page_height = Twips(12240)
    for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'): setattr(sec, m, Twips(720))
    cp = doc.paragraphs[0] if doc.paragraphs else doc.add_paragraph()
    run = cp.add_run(title); run.font.bold = True; run.font.size = Pt(11)
    cp.paragraph_format.space_before = Pt(0); cp.paragraph_format.space_after = Pt(3); cp.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=len(rows), cols=len(grid)); t.style = doc.styles['Table Grid']; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    # table properties in the order required by the schema: style, width, alignment, layout, cell margins, look
    tblPr = t._tbl.tblPr
    style_, jc_, look_ = tblPr.find(qn('w:tblStyle')), tblPr.find(qn('w:jc')), tblPr.find(qn('w:tblLook'))
    for ch in list(tblPr): tblPr.remove(ch)
    tw = OxmlElement('w:tblW'); tw.set(qn('w:w'), str(sum(grid))); tw.set(qn('w:type'), 'dxa')
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed')
    mar = OxmlElement('w:tblCellMar')
    for side, v in (('top', 20), ('left', 45), ('bottom', 20), ('right', 45)):
        e = OxmlElement(f'w:{side}'); e.set(qn('w:w'), str(v)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    for el in (style_, tw, jc_, lay, mar, look_):
        if el is not None: tblPr.append(el)
    for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), grid): gc.set(qn('w:w'), str(w))
    for i, row in enumerate(rows):
        tr = t.rows[i]._tr; trPr = tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit'); trPr.append(cs)
        if i == 0:
            hd = OxmlElement('w:tblHeader'); trPr.append(hd)
        for j, v in enumerate(row):
            fill = HEAD if i == 0 else (TINT[v] if j in tint_cols else None)
            set_cell(t.rows[i].cells[j], v, grid[j], bold=(i == 0), fill=fill, center=(i > 0 and j in centre_cols))
    npar = doc.add_paragraph(); npf = npar.paragraph_format; npf.space_before = Pt(4); npf.space_after = Pt(10)
    npar.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    nr = npar.add_run(note); nr.font.size = Pt(10)
    cpp = doc.core_properties; cpp.title = title; cpp.author = ''; cpp.last_modified_by = ''; cpp.revision = 1; cpp.comments = ''
    zoom = doc.settings.element.find(qn('w:zoom'))
    if zoom is not None: zoom.set(qn('w:percent'), '100')
    buf = io.BytesIO(); doc.save(buf); buf.seek(0)
    # repack without dates: fixed ZIP entry times; creation and modification dates removed from docProps/core.xml
    zin = zipfile.ZipFile(buf)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename == 'docProps/thumbnail.jpeg': continue          # template thumbnail, not this document
            data = zin.read(info.filename)
            if info.filename == '_rels/.rels':
                data = re.sub(rb'<Relationship [^>]*Target="docProps/thumbnail.jpeg"/>', b'', data)
            if info.filename == '[Content_Types].xml':
                data = re.sub(rb'<Override PartName="/docProps/thumbnail.jpeg"[^>]*/>', b'', data)
            if info.filename == 'docProps/core.xml':
                data = re.sub(rb'<dcterms:(created|modified)[^>]*>[^<]*</dcterms:\1>', b'', data)
            zi = zipfile.ZipInfo(info.filename, date_time=(1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zout.writestr(zi, data)
    return path


T1 = rcsv(os.path.join(REPO, 'tables', 'Table1_reproduced.csv'))
T2 = rcsv(os.path.join(REPO, 'tables', 'Table2_reproduced.csv'))
assert len(T1) == 12 and len(T1[0]) == 8 and len(T2) == 16 and len(T2[0]) == 8, (len(T1), len(T2))
build(TITLE1, NOTE1, T1, GRID1, centre_cols=set(), tint_cols={2, 3, 4, 5, 6}, path=os.path.join(OUT, 'Table1.docx'))
build(TITLE2, NOTE2, T2, GRID2, centre_cols={1, 2, 3, 4, 5, 6}, tint_cols=set(), path=os.path.join(OUT, 'Table2.docx'))
print('written', os.path.join(OUT, 'Table1.docx'), os.path.join(OUT, 'Table2.docx'))
