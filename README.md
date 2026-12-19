# Southern Bypass Project – Project Management & Contracts System (SAB)

A single web application that keeps **every record of the Southern Bypass Project in one place**
and helps you **answer letters and DRB disputes**.

| Register | What it holds |
|---|---|
| ✉ **Correspondence / Letters** | Every incoming & outgoing letter: ref. no., date, parties, category (EOT, IPC, ROW, Utility, Variation, Claim…), text, scan, reply-due date, status, cross-references to earlier letters |
| ▦ **Daily Progress Reports (DPR)** | Date, chainage, side, activity (Earthwork, GSB, WMM, DBM, BC, structures…), planned vs achieved qty, manpower, machinery, weather, hindrances, photos |
| ▤ **Monthly Progress Reports (MPR)** | Physical & financial progress (planned vs actual), IPC status, achievements, issues, next-month plan; **auto-generated from DPRs** and printable / save-as-PDF |
| ⚖ **DRB Disputes** | Dispute no., parties, clauses, notice/referral dates, amount & EOT claimed, status, facts, both sides' cases, DRB recommendation, **proceedings timeline** (SoC, SoD, rejoinder, hearings, recommendation…), linked letters |
| 🗀 **Document Repository** | Contract agreement, schedules, drawings, MoMs, approvals, BGs, insurance, test reports… with revisions and files |

## Answering letters and DRB disputes

On any letter or dispute click **Answer** / **Draft DRB submission**:

1. Choose the document type – *Reply, Rejoinder, Reminder* for letters; *Statement of Claim, Statement of Defence, Rejoinder,
   Written Submission, Reply to DRB Query, Notice of Dissatisfaction, Hearing notes* for disputes.
2. Optionally type the key points you want to make.
3. **Generate template draft** (works offline) – a properly structured letter / DRB submission pre-filled with the
   project details, the letter or dispute data, the chronology and all linked correspondence.
   **or** **Draft with AI (Claude)** – a complete first draft written from the same context (needs an API key, see below).
4. Edit, **save the draft to the record**, then **Register as issued letter** – this creates the outgoing letter in
   the register, links it to the original and marks the original *Replied*.

Drafts are a starting point: check every fact, date, amount and clause before issue.

## 🔗 Connected Folders – Desktop, OneDrive, Google Drive always up to date

Sidebar → **🔗 Connected Folders** → **⚡ Connect Desktop + all cloud drives found** (or connect only chosen project
folders). Every document in them is indexed – letters, notes, PDFs, Word, Excel, images – **without copying the files**.
SAB re-checks every 10 minutes (Project Settings → *Re-check connected folders every*): new files are added, edited files
re-read, deleted / moved files marked missing (records kept). First indexing of a big cloud drive takes time because each
file is downloaded once to be read. If macOS blocks access: System Settings → Privacy & Security → Full Disk Access →
Terminal.

## 🤖 Assistant – give a task in plain words

Sidebar → **🤖 Assistant**. Type a task in English or Hindi, e.g.

- *"Which letters are pending reply and overdue?"*
- *"Summarise all correspondence on POWERGRID line shifting chronologically."*
- *"Prepare a note for approval of the contractor's EOT application based on all relevant letters and save it."*
- *"Draft a letter to the contractor asking compliance of IE letter 1056 within 7 days."*
- *"Mark letter 115 reply required by 20 Nov."* · *"Add today's DPR: GSB 450 cum at Ch 5+000–5+800 LHS."*

Claude searches all records and connected-folder files, opens the original documents (including scanned PDFs), does the
work, saves notes / draft letters, and lists every change it made with links. Follow-up questions continue the same
conversation. Needs the API key (below). The records and files it reads are sent to the Anthropic API for that task.

## ✔ Verify a document before issue

Checks a finished note / letter against the records and reports **errors** (must fix), **to check** (could not
confirm) and **confirmed** items:

- every letter number quoted exists in Correspondence and **the date quoted with it matches the register**;
- **day counts** between two dates in the same sentence ("from 01.01.2026 to 31.03.2026 i.e. 90 days");
- impossible dates (30.02, 31.06), amounts (₹ / Rs / crore / lakh) and chainages present in the records;
- unfilled blanks: `[ ]`, `____`, `XX`, `TBD`;
- optional **AI fact check**: Claude compares every statement with the source letters / documents and marks it
  supported / contradicted / not found, quoting the evidence and giving the correction.

Where to run it:
- **In SAB:** sidebar → **✔ Verify a document** (paste text or upload .docx / .pdf), or the **✔ Verify** button on any
  letter / note, or **✔ Verify this draft** under a composed draft. The 🤖 Assistant runs the same check on every
  document it writes and fixes the errors before saving.
- **In Terminal:** `python3 verify_doc.py "~/Desktop/Note on EOT.docx" --ai` (or `pbpaste | python3 verify_doc.py -`
  to check whatever you copied). Exit code 0 = passed, 1 = errors.
- **In any AI chat:** paste the prompt in `chat-tools/VERIFY_PROMPT.md` after the task. In Claude you can instead
  install `chat-tools/fact-check.zip` as a skill once and then just type **"verify"** after any task.

## Bring in all your existing files in one go

Sidebar → **⇪ Bulk Import Files** → **Choose a whole folder** (Desktop, Downloads, Google Drive, OneDrive, pen drive –
sub-folders included) → **Start import**.

- Names containing *Letter / Ltr / Notice / Reply / dated …* are filed as **Letters**; *Note…* files as Note Sheets;
  everything else goes to the **Document Repository** with a guessed type (Drawing, MoM, IPC, EOT, BG, Test Report…).
  Or choose "All as Letters" / "All as Documents".
- Letter no., date, sender (AE/IE, Authority, Contractor), category (EOT, IPC, ROW, Utility…) and subject are read from the
  file name and the text inside PDFs / Word files. That text is stored so **search finds words inside your documents**
  (scanned PDFs have no text; they are imported but only searchable by name).
- Files already imported are skipped, so you can run it again whenever new files arrive.
- Command-line alternative: `python3 import_folder.py ~/Desktop/SAB "~/Library/CloudStorage/GoogleDrive-…/My Drive/SAB"`

Review imported letters afterwards and set *Reply Required*, direction and status where needed.

## ✍ Make a Note / Letter from my records (on demand)

Sidebar → **✍ Make Note / Letter**:

1. Choose what to prepare – Note Sheet, Letter, Reply, Notice to Contractor, Office Order, MoM / Agenda, Brief for RO/HQ.
2. Write what you need in plain words, e.g. *"Note for approval of provisional EOT-2 of 210 days for ROW delay at
   Ch 12+300, based on IE letter 1056 and our letter 702"*. Optionally add who it is addressed / put up to and points
   that must be included.
3. **Find relevant records** – the system searches every imported letter, note sheet, document, DRB dispute and MPR
   (including the text inside the files) and ticks the best matches. Tick / untick as needed.
4. **Write it with AI** – Claude writes the complete note / letter using only the ticked records (it also reads scanned
   PDFs), quotes letter numbers and dates exactly, puts `[placeholders]` instead of guessing, follows the format of your
   own earlier Note Sheets / outgoing letters, and lists *Sources used* and *To verify* at the end.
   Without an API key, **Make a blank format** gives the correct structure with the references filled in.
5. Edit, then **Save** (notes → Document Repository as *Note Sheet*; letters → Correspondence as *Draft*) and
   **Download Word (.docx)**.

The more of your past notes and letters you import, the better it matches your office's format.

## Other features
- Dashboard: overdue replies (highlighted), letters awaiting reply, active disputes and next hearing dates, open claim
  value, latest DPR and MPR progress bars.
- Global search across all registers and saved drafts.
- Filters on every register; **CSV export** (opens in Excel) for every register.
- File attachments (PDF, Word, Excel, images, DWG, ZIP…) on every record.
- Project settings (project name, contract no., parties, our role, signatory) used in all drafts and reports.

## 🧭 PIU Ayodhya Assistant – Claude plugin (v2)

The folder `piu-ayodhya-assistant/` is the Claude skill for all Manager (Technical) work at NHAI PIU Ayodhya: letters and
office notes, searching every chat / mailbox / drive / connected PC folder and the office registers, detailed estimates and
MoRTH SDB rate analyses, CAD drawings (DXF + PDF), land acquisition and compensation, design notes and contract matters
(COS, EOT, IPC, DRB). See `piu-ayodhya-assistant/README.md`. To install by hand, upload
`chat-tools/piu-ayodhya-assistant-v2.zip` on claude.ai (Customize → Plugins/Skills).

## Install & run

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python seed_demo.py          # optional: load sample data to explore
python run.py                # open http://127.0.0.1:5000
```

**Easiest:** double-click **`Start SAB.command`** (Mac – first time right-click → Open) or
**`Start SAB (Windows).bat`**. It installs what is needed, starts the app and opens http://127.0.0.1:8000.

Share with your team on the site-office network: `python run.py --host 0.0.0.0` (or, for production,
`waitress-serve --port=8000 wsgi:app`). There is no login yet, so only run it on a trusted network.

### Enable AI drafting (optional)

```bash
export ANTHROPIC_API_KEY=sk-ant-...      # Windows: set ANTHROPIC_API_KEY=sk-ant-...
python run.py
```

Or save the key once in a file named `anthropic_key.txt` inside your data folder (`Documents/SAB-Data`):
`echo sk-ant-... > ~/Documents/SAB-Data/anthropic_key.txt` – the app reads it at start-up.

The model defaults to `claude-opus-5-5`; override with `SAB_CLAUDE_MODEL`. Without a key the app works fully and
uses template drafts.

### Where the data lives
Everything is in **`Documents/SAB-Data`** (`sab.sqlite3` + `uploads/`), outside the code folder, so downloading a
new version of the app never touches your records. (If an older `data/` folder exists next to the code, that is used
instead.) **Back up this folder regularly.** Change the location with `SAB_DATA_DIR`. Set `SAB_SECRET_KEY` to a random value in production.

## Customising
All registers are defined in `sab/modules.py`. To add a field, category, activity or dispute status, add one line
there – the database column, forms, lists, CSV export and search update automatically.

## Tests
```bash
python -m pytest -q
```

## Project layout
```
Start SAB.command       double-click starter (Mac); "Start SAB (Windows).bat" for Windows
run.py / wsgi.py        start the app
import_folder.py        bulk-import folders from the command line
seed_demo.py            sample data
sab/modules.py          register definitions (fields, categories, activities, statuses)
sab/db.py               SQLite storage
sab/app.py              web routes (registers, dashboard, MPR generation, drafting, search, settings)
sab/assistant.py        Assistant: Claude tool loop over the project database and files
sab/sync.py             connected folders: background indexing of Desktop / OneDrive / Google Drive
sab/verify.py           document verification: rule checks + AI fact check
verify_doc.py           verify a file / text from the command line
chat-tools/             VERIFY_PROMPT.md (paste in any chat) and fact-check skill (fact-check.zip) for Claude
sab/compose.py          on-demand notes / letters: record search, AI prompt, Word export
sab/importer.py         bulk import: auto-filing, text extraction, duplicate check
sab/drafting.py         letter / DRB template drafts and Claude AI drafting
sab/templates/          HTML pages
tests/                  automated tests
```
