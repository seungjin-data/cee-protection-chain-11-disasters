"""Vector PDF of the table files: converted by LibreOffice, then the creation date, XMP metadata, LibreOffice's document
checksum and the random document ID removed with pikepdf (a fixed ID is written), so that re-conversion of the same Word file
gives the same bytes.
Usage: python3 pdf_tables.py <in.pdf> <out.pdf>"""
import sys, pikepdf
with pikepdf.open(sys.argv[1]) as pdf:
    for k in ('/CreationDate', '/ModDate'):
        if k in pdf.docinfo: del pdf.docinfo[k]
    if '/Metadata' in pdf.Root: del pdf.Root['/Metadata']
    for k in ('/DocChecksum', '/ID'):
        if k in pdf.trailer: del pdf.trailer[k]
    pdf.save(sys.argv[2], static_id=True)
