"""Verify a finished note / letter / report against the project's own records.

Two layers:
  1. Rule checks (always, offline, instant):
     - every letter number quoted exists in the Correspondence register, and the date quoted
       with it matches the register;
     - dates are real calendar dates; "N days" between two dates in the same sentence is right;
     - amounts, chainages and day-counts appear somewhere in the records;
     - no unfilled placeholders ([ ], ____, TBD, XX) are left.
  2. AI fact check (optional, needs the API key): Claude compares every factual statement with
     the source records and reports supported / contradicted / not found, with the evidence.

Findings have a level: "error" (wrong - must fix), "warning" (could not confirm - check), "ok".
"""
import re
from datetime import date, datetime
from typing import List, Literal

from . import compose
from . import db as store

DATE_RX = re.compile(r"\b(\d{1,2})[./-](\d{1,2})[./-](\d{4})\b|\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
REF_RX = re.compile(
    r"(?:letter\s*no\.?|ltr\.?\s*no\.?|letter\s*number|ref(?:erence)?\.?\s*no\.?|vide\s*(?:letter\s*)?no\.?|\bno\.)"
    r"\s*[:\-]?\s*([A-Za-z0-9][A-Za-z0-9/\-._()&]*\d[A-Za-z0-9/\-._()&]*)"
    r"(?:[\s,]*(?:dated|dt\.?|date[d]?|of)\s*[:\-]?\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4}|\d{4}-\d{1,2}-\d{1,2}))?",
    re.I)
AMOUNT_RX = re.compile(r"(?:₹|rs\.?|inr)\s*([\d,]+(?:\.\d+)?)\s*(crore|cr\.?|lakh|lakhs|lac)?", re.I)
CHAINAGE_RX = re.compile(r"\b(?:ch(?:ainage)?\.?\s*)?(\d{1,3}\+\d{3})\b", re.I)
DAYS_RX = re.compile(r"\b(\d{1,4})\s*(?:\(\w+\)\s*)?days\b", re.I)
PLACEHOLDER_RX = re.compile(r"\[[^\]\n]{0,60}\]|_{3,}|\bTBD\b|\bXX+\b|\?\?+")


def _parse_date(m_or_text):
    if isinstance(m_or_text, str):
        m = DATE_RX.search(m_or_text)
        if not m:
            return None, m_or_text
    else:
        m = m_or_text
    g = m.groups()
    try:
        if g[0]:
            return date(int(g[2]), int(g[1]), int(g[0])), m.group(0)
        return date(int(g[3]), int(g[4]), int(g[5])), m.group(0)
    except ValueError:
        return False, m.group(0)  # not a real calendar date


def _norm(s):
    return re.sub(r"[\s.]", "", (s or "").lower())


def _dmy(d):
    return d.strftime("%d.%m.%Y") if d else "?"


def _find_letter(ref):
    """Exact or close match of a letter reference in the register."""
    db = store.get_db()
    n = _norm(ref)
    rows = db.execute("SELECT id, ref_no, letter_date, subject FROM letters").fetchall()
    exact = [r for r in rows if _norm(r["ref_no"]) == n]
    if exact:
        return exact, "exact"
    tail = [r for r in rows if _norm(r["ref_no"]).endswith("/" + n) or _norm(r["ref_no"]).endswith("-" + n)
            or (len(n) >= 3 and n.isdigit() and re.search(r"(^|\D)" + re.escape(n) + r"($|\D)", _norm(r["ref_no"])))]
    return tail, "partial" if tail else None


def _in_records(needle):
    """Is this text present anywhere in the records? Returns a short label of the first match."""
    db = store.get_db()
    like = f"%{needle}%"
    for module, cols in (("letters", ["ref_no", "subject", "body"]), ("documents", ["title", "description"]),
                         ("drb", ["title", "facts", "claimant_case", "our_position", "drb_recommendation",
                                  "amount_claimed", "eot_claimed_days"]),
                         ("mpr", ["key_achievements", "issues", "ipc_status", "financial_planned", "financial_actual"]),
                         ("dpr", ["chainage_from", "chainage_to", "hindrances", "qty_achieved", "qty_planned"])):
        where = " OR ".join(f'"{c}" LIKE ?' for c in cols)
        row = db.execute(f'SELECT * FROM "{module}" WHERE {where} LIMIT 1', [like] * len(cols)).fetchone()
        if row:
            return module, row["id"], (compose.describe(module, row) if module in compose.SOURCES else f"DPR {row['report_date']}")
    return None


def _sentences(text):
    return [s for s in re.split(r"(?<=[.;])\s+(?=[A-Z(])|\n+", text) if s.strip()]


def rule_checks(text):
    findings = []

    def add(level, kind, item, detail, link=None):
        findings.append({"level": level, "kind": kind, "item": item, "detail": detail, "link": link})

    # 1. calendar dates
    for m in DATE_RX.finditer(text):
        d, raw = _parse_date(m)
        if d is False:
            add("error", "Date", raw, "Not a real calendar date.")
        elif d and d.year > date.today().year + 5:
            add("warning", "Date", raw, "Date is far in the future - check the year.")

    # 2. letter references (+ the date quoted with them)
    seen = set()
    for m in REF_RX.finditer(text):
        ref, quoted = m.group(1).strip(".,;)"), m.group(2)
        key = (_norm(ref), quoted)
        if key in seen or len(ref) < 2:
            continue
        seen.add(key)
        rows, how = _find_letter(ref)
        qd = _parse_date(quoted)[0] if quoted else None
        if not rows:
            add("warning", "Letter ref", ref + (f" dt {quoted}" if quoted else ""),
                "Not found in the Correspondence register - check the number or import the letter.")
            continue
        if qd:
            match = [r for r in rows if r["letter_date"] == qd.isoformat()]
            if match:
                r = match[0]
                add("ok", "Letter ref", f"{ref} dt {quoted}", f"Matches register: {r['ref_no']} - {r['subject'] or ''}",
                    f"/m/letters/{r['id']}")
            elif any(r["letter_date"] for r in rows):
                r = rows[0]
                add("error", "Letter date", f"{ref} dt {quoted}",
                    f"Register shows {r['ref_no']} dated {compose._dmy(r['letter_date'])}" +
                    (" (and other letters with this number)" if len(rows) > 1 else ""), f"/m/letters/{r['id']}")
            else:
                add("warning", "Letter ref", f"{ref} dt {quoted}", "Letter found but its date is not recorded.",
                    f"/m/letters/{rows[0]['id']}")
        else:
            r = rows[0]
            add("ok" if how == "exact" else "warning", "Letter ref", ref,
                (f"Found: {r['ref_no']} dt {compose._dmy(r['letter_date'])}" if how == "exact"
                 else f"Only a partial match: {r['ref_no']} dt {compose._dmy(r['letter_date'])} - confirm it is the same letter"),
                f"/m/letters/{r['id']}")

    # 3. "N days" between two dates in the same sentence
    for s in _sentences(text):
        dates = [d for d in (_parse_date(m)[0] for m in DATE_RX.finditer(s)) if d]
        days = [int(x) for x in DAYS_RX.findall(s)]
        if len(dates) == 2 and len(days) == 1:
            diff = abs((dates[1] - dates[0]).days)
            if days[0] not in (diff, diff + 1):
                add("error", "Day count", s.strip()[:160],
                    f"{_dmy(dates[0])} to {_dmy(dates[1])} is {diff} days ({diff + 1} counting both days), not {days[0]}.")
            else:
                add("ok", "Day count", f"{days[0]} days", f"{_dmy(dates[0])} to {_dmy(dates[1])} is correct.")

    # 4. amounts, chainages, day counts present in the records
    for rx, kind in ((AMOUNT_RX, "Amount"), (CHAINAGE_RX, "Chainage")):
        done = set()
        for m in rx.finditer(text):
            val = m.group(1).rstrip(".,")
            if val in done or val in ("0",):
                continue
            done.add(val)
            hit = _in_records(val) or (_in_records(val.replace(",", "")) if "," in val else None)
            if hit:
                add("ok", kind, m.group(0).strip(), f"Appears in {hit[2]}", f"/m/{hit[0]}/{hit[1]}")
            else:
                add("warning", kind, m.group(0).strip(), "Not found in any record - confirm the figure from the source.")

    # 5. unfilled placeholders
    ph = [m.group(0) for m in PLACEHOLDER_RX.finditer(text)]
    if ph:
        uniq = list(dict.fromkeys(ph))
        add("error", "Placeholder", ", ".join(uniq[:8]) + (" …" if len(uniq) > 8 else ""),
            f"{len(ph)} blank(s) / placeholder(s) still to be filled before issue.")
    return findings


# ----------------------------------------------------------------------------- AI fact check

try:
    from pydantic import BaseModel

    class Claim(BaseModel):
        statement: str
        verdict: Literal["supported", "contradicted", "not_found", "judgement"]
        evidence: str
        source: str
        correction: str

    class FactCheck(BaseModel):
        claims: List[Claim]
        overall: str
except ImportError:  # pragma: no cover
    FactCheck = None

AI_SYSTEM = """You are a meticulous fact-checker for an Indian highway project office (NHAI / Authority's Engineer / Contractor correspondence). You receive a DRAFT document and SOURCE RECORDS from the project's own register.

Check every factual statement in the draft: letter numbers and dates, who wrote to whom, chainages, quantities, amounts, day counts, dates of events, contract clauses, names, status of works, and what each referred letter actually says.

For each statement give a verdict:
- supported: the sources confirm it (quote the exact supporting words in evidence and name the source);
- contradicted: the sources say something different (quote it, and give the corrected wording in correction);
- not_found: the sources neither confirm nor contradict it;
- judgement: an opinion, recommendation or legal interpretation rather than a fact (say if it is reasonable on the facts).
Also check arithmetic (totals, differences, day counts) and internal consistency (the same fact stated two different ways). Do not invent evidence: only quote what is in the sources. Keep evidence under 300 characters. In "overall" give a 2-3 line verdict: is the draft safe to issue, and what must be fixed first."""


def ai_check(text, upload_folder):
    """Return (dict with claims/overall, error)."""
    from . import drafting
    if not drafting.ai_available():
        return None, "AI check skipped - no API key (add it in Project Settings)."
    if FactCheck is None:
        return None, "pydantic is not installed."
    import anthropic
    hits = compose.find_sources(text, limit=12)
    selected, seen = [], set()
    for m in REF_RX.finditer(text):
        rows, _ = _find_letter(m.group(1).strip(".,;)"))
        for r in rows[:2]:
            if ("letters", r["id"]) not in seen:
                seen.add(("letters", r["id"]))
                selected.append(("letters", store.get_record("letters", r["id"])))
    for h in hits:
        if (h["module"], h["id"]) not in seen:
            seen.add((h["module"], h["id"]))
            selected.append((h["module"], store.get_record(h["module"], h["id"])))
    content = compose.build_content("check", "Fact-check the DRAFT below against the SOURCE RECORDS.",
                                    selected[:20], store.get_settings(), upload_folder)
    content[-1]["text"] += "\n\n=== DRAFT TO CHECK ===\n" + text
    try:
        client = anthropic.Anthropic()
        resp = client.beta.messages.parse(
            model=drafting.os.environ.get("SAB_CLAUDE_MODEL", "claude-opus-5-5"), max_tokens=16000,
            system=AI_SYSTEM, messages=[{"role": "user", "content": content}],
            output_format=FactCheck, output_config={"effort": "high"},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default")
    except anthropic.AuthenticationError:
        return None, "Anthropic rejected the API key - fix it in Project Settings."
    except anthropic.APIStatusError as e:
        return None, f"Anthropic API error {e.status_code}: {e.message}"
    except anthropic.APIConnectionError:
        return None, "Could not reach the Anthropic API (internet)."
    except Exception as e:
        return None, f"AI check failed: {e}"
    if resp.stop_reason == "refusal" or resp.parsed_output is None:
        return None, "AI check did not return a result (declined or cut short)."
    out = resp.parsed_output.model_dump()
    out["sources"] = [compose.describe(m, r) for m, r in selected[:20]]
    return out, None


def verify(text, upload_folder=None, use_ai=False):
    findings = sorted(rule_checks(text or ""), key=lambda f: ["error", "warning", "ok"].index(f["level"]))
    result = {"checked_at": datetime.now().strftime("%d.%m.%Y %H:%M"), "findings": findings,
              "errors": sum(f["level"] == "error" for f in findings),
              "warnings": sum(f["level"] == "warning" for f in findings),
              "ok": sum(f["level"] == "ok" for f in findings), "ai": None, "ai_error": None}
    if use_ai:
        result["ai"], result["ai_error"] = ai_check(text, upload_folder)
        if result["ai"]:
            for c in result["ai"]["claims"]:
                if c["verdict"] == "contradicted":
                    result["errors"] += 1
                elif c["verdict"] == "not_found":
                    result["warnings"] += 1
    result["passed"] = result["errors"] == 0
    return result


def report_text(result):
    """Plain-text report for the command line."""
    icon = {"error": "✗ ERROR  ", "warning": "! CHECK  ", "ok": "✓ OK     "}
    lines = [f"Verification {result['checked_at']}: {result['errors']} error(s), {result['warnings']} to check, "
             f"{result['ok']} confirmed", ""]
    for f in sorted(result["findings"], key=lambda f: ["error", "warning", "ok"].index(f["level"])):
        lines.append(f"{icon[f['level']]}{f['kind']}: {f['item']}\n          {f['detail']}")
    if result["ai"]:
        lines += ["", "AI FACT CHECK", result["ai"]["overall"], ""]
        mark = {"supported": "✓", "contradicted": "✗", "not_found": "?", "judgement": "~"}
        for c in result["ai"]["claims"]:
            lines.append(f"{mark[c['verdict']]} {c['statement']}")
            if c["evidence"]:
                lines.append(f"    evidence ({c['source']}): {c['evidence']}")
            if c["correction"]:
                lines.append(f"    correction: {c['correction']}")
    elif result["ai_error"]:
        lines += ["", result["ai_error"]]
    lines += ["", "RESULT: " + ("PASSED - no errors found" if result["passed"] else "NOT PASSED - fix the errors above")]
    return "\n".join(lines)
