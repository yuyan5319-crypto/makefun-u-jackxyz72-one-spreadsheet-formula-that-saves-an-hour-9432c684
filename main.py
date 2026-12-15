#!/usr/bin/env python3
"""Write the entry: one Google Sheets formula that cleans and totals
a messy customer/amount export in a single spill, replacing the usual
hour of find-and-replace, de-duplicating name variants, converting
"$1,000"-style text to numbers, and pivot-sorting by hand."""

import os

ENTRY = """THE ONE-CELL RECONCILER (Google Sheets, paste D2)
=LET(a,ARRAYFORMULA(TRIM(LOWER(A2:A1000))),b,ARRAYFORMULA(IFERROR(VALUE(SUBSTITUTE(B2:B1000,"$","")),0)),QUERY({a,b},"select Col1,sum(Col2) where Col1<>'' group by Col1 order by sum(Col2) desc label Col1 'Customer',sum(Col2) 'Total'",0))

WHEN: a raw export (names A, amounts B) needs customer totals, but names repeat as " Ana "/"ana" and amounts are text like $1,000. One paste cleans, converts, groups, sorts biggest-first, no helper columns or pivot.

EXAMPLE A:B in -> D:E out
" Ana " | $120 -> Customer | Total
ana | 80       -> ben | 1000
Ben | $1,000   -> ana | 200
(blank) | 50
Ben | (blank)
Blank name dropped; empty = 0.

ERROR CHECKLIST
- Sheets only; Excel has no QUERY.
- Equal-height ranges from row 2, else header totals as a customer.
- "120 USD"/"(50)" fail VALUE, silently count 0: scan for stray 0s.
- Separators must match locale; 1.000,50 needs swapping first.
- Keep spill area empty or #REF!; raise 1000 if outgrown.
"""


def check_gate(text: str) -> None:
    """Mirror the sealed gate: UTF-8 text of 1 to 1000 characters,
    not only white space. Fail loudly here rather than ship invalid."""
    if not 1 <= len(text) <= 1000:
        raise SystemExit(f"gate: {len(text)} characters, need 1..1000")
    if not text.strip():
        raise SystemExit("gate: entry is only white space")
    text.encode("utf-8")  # raises if not encodable as UTF-8


def main() -> None:
    check_gate(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(ENTRY)
    with open(path, encoding="utf-8") as fh:
        written = fh.read()
    check_gate(written)
    if written != ENTRY:
        raise SystemExit("read-back mismatch: entry.txt differs from ENTRY")
    print(f"wrote {path}: {len(written)} characters, gate OK")


if __name__ == "__main__":
    main()
