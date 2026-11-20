"""Verify a note / letter against the SAB records from the command line.

    python3 verify_doc.py "~/Desktop/Note on EOT.docx"          # rule checks (instant, offline)
    python3 verify_doc.py note.docx --ai                         # + AI fact check of every statement
    python3 verify_doc.py --text "vide letter no. 1056 dated 14.09.2026 ..."
    pbpaste | python3 verify_doc.py -                            # check whatever you copied (Mac)

Exit code 0 = passed (no errors), 1 = errors found - so it can be used in scripts.
"""
import argparse
import os
import sys

os.environ.setdefault("SAB_NO_SYNC", "1")  # don't start the folder sync for a one-off check

from sab import importer
from sab import verify
from sab.app import create_app

p = argparse.ArgumentParser(description="Verify a document against the SAB records")
p.add_argument("file", nargs="?", help="Word / PDF / text file, or - to read from standard input")
p.add_argument("--text", help="check this text instead of a file")
p.add_argument("--ai", action="store_true", help="also run the AI fact check (needs the API key)")
a = p.parse_args()

if a.text:
    text = a.text
elif a.file == "-":
    text = sys.stdin.read()
elif a.file:
    path = os.path.expanduser(a.file)
    if not os.path.isfile(path):
        sys.exit(f"File not found: {path}")
    text = importer.extract_text(path, path.rsplit(".", 1)[-1])
    if not text.strip():
        sys.exit("Could not read text from this file (scanned PDF?). Paste the text with --text instead.")
else:
    p.print_help()
    sys.exit(2)

app = create_app()
with app.app_context():
    result = verify.verify(text, app.config["UPLOAD_FOLDER"], use_ai=a.ai)
print(verify.report_text(result))
sys.exit(0 if result["passed"] else 1)
