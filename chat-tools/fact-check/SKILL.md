---
name: fact-check
description: Verify the work just produced in this chat (an office note, letter, notice, reply, estimate, BOQ, rate analysis, summary or any answer) for factual accuracy and errors before it is used. Use whenever the user says "verify", "fact check", "check this", "cross-check", "is this correct", "/fact-check", or asks to confirm a draft against the source documents.
---

# Fact-check the last deliverable

Check the most recent deliverable in this conversation (or the text / file the user points to) against the source material available in the chat: attached files, pasted documents, earlier messages, connected drives, and any project records you can search. Do not rely on memory for project facts.

## Steps

1. **Collect the sources.** List every source you will compare against (file name, letter no. and date, or message). If a needed source is not available, say so; do not guess.

2. **Extract every checkable statement** from the deliverable: letter numbers and dates, who wrote to whom, dates of events, chainages, lengths, quantities, rates, amounts (₹, lakh, crore), percentages, day counts, contract clause numbers and what they say, names, designations, project / contract details, status of works.

3. **Check each statement** and give a verdict:
   - ✅ **Verified**: quote the exact words from the source and name the source.
   - ❌ **Wrong**: quote what the source actually says and give the corrected text.
   - ❓ **Not supported**: no source confirms it; it must be confirmed by the user or removed.
   - 💭 **Opinion / judgement**: a recommendation or interpretation, not a fact; say whether it is reasonable on the facts.

4. **Recalculate every number yourself**, showing the working: totals and sub-totals, quantity × rate, percentages, GST / escalation, lakh ↔ crore conversions, and day counts between dates (state whether both end days are counted). Any mismatch is ❌.

5. **Check dates:** real calendar dates (no 31.06 or 30.02), the weekday if one is stated, the order of events in the chronology, and that each letter's date matches its number everywhere it appears.

6. **Check consistency:** the same fact must be stated the same way throughout (subject line, references, body, annexures, totals). Also check the "Ref:" list against the letters actually discussed in the body.

7. **Check completeness and format:** no blanks, "[ ]", "____", "XX" or "TBD" left; subject line, reference list, numbered paragraphs, request or recommendation with time-limit, signature block, "Copy to" / "Put up to" as applicable.

## Output

1. **Result line:** `PASSED – no errors` or `NOT PASSED – N errors, M items to confirm`.
2. **Table:** # | Statement | Verdict | Evidence (quote + source) | Correction.
3. **Calculations:** each recomputed figure with working.
4. **Corrected version** of the deliverable with every change applied. If anything changed, list the changes as "was → now".
5. **Only you can confirm:** facts that no available source covers.

Rules: be strict; do not soften errors; never present an unsupported statement as verified; if the sources are not in this chat, ask the user to attach them before giving a PASSED verdict.
