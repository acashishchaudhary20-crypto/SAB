#!/usr/bin/env python3
"""Indian number formatting for estimates and notes.

    python3 indian_format.py 16717769          -> grouping, words, say crore
    from indian_format import inr, words, say_crore
"""
import sys
from decimal import Decimal, ROUND_HALF_UP

_ONES = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
         "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen",
         "Eighteen", "Nineteen"]
_TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]


def _round(n, places=0):
    q = Decimal(1).scaleb(-places)
    return Decimal(str(n)).quantize(q, rounding=ROUND_HALF_UP)


def inr(n, places=0):
    """1,67,17,769 style grouping. Rounds half up."""
    d = _round(n, places)
    neg = d < 0
    s = f"{abs(d):.{places}f}"
    whole, _, frac = s.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        whole = ",".join(parts + [tail])
    out = whole + ("." + frac if frac else "")
    return ("-" if neg else "") + out


def _two(n):
    return _ONES[n] if n < 20 else (_TENS[n // 10] + (" " + _ONES[n % 10] if n % 10 else ""))


def _three(n):
    h, r = divmod(n, 100)
    s = (_ONES[h] + " Hundred") if h else ""
    if r:
        s += (" " if s else "") + _two(r)
    return s


def words(n):
    """Rupees ... Only, Indian system (crore, lakh, thousand). Paise if any."""
    d = _round(n, 2)
    rupees = int(d)
    paise = int((d - rupees) * 100)
    if rupees == 0 and paise == 0:
        return "Rupees Zero Only"
    parts = []
    crore, rest = divmod(rupees, 10**7)
    if crore:
        parts.append((words(crore)[7:-5] if crore >= 1000 else _three(crore)) + " Crore")
    lakh, rest = divmod(rest, 10**5)
    if lakh:
        parts.append(_two(lakh) + " Lakh")
    th, rest = divmod(rest, 1000)
    if th:
        parts.append(_two(th) + " Thousand")
    if rest:
        parts.append(_three(rest))
    s = "Rupees " + " ".join(parts) if parts else "Rupees Zero"
    if paise:
        s += " and Paise " + _two(paise)
    return s + " Only"


def say_crore(n, places=2):
    return f"say Rs {_round(Decimal(str(n)) / Decimal(10**7), places)} crore"


def lakh(n, places=2):
    return f"Rs {_round(Decimal(str(n)) / Decimal(10**5), places)} lakh"


if __name__ == "__main__":
    for a in sys.argv[1:] or ["16717769"]:
        v = Decimal(a.replace(",", ""))
        print(f"Rs {inr(v)}/-  |  {words(v)}  |  {say_crore(v)}  |  {lakh(v)}")
