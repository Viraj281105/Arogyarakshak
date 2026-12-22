"""
Matching bill lines to the full CGHS list. Plan and pass marks: docs/evaluation/cghs-full-list.md.

Scores what the audit does: the hand-picked table first, then the full list. INVENTED bill lines.
"""

from typing import Any, Dict, List

from billnyay.full_list import find
from billnyay.matching import match_key


def evaluate_bill_lines(rows: List[Dict[str, Any]], curated: Dict[str, Any]) -> Dict[str, Any]:
    counts = {k: 0 for k in ("right_rate", "wrong_rate", "right_offered_to_choose", "right_no_rate", "one_right_row_only_offered", "missed")}
    offered_for_nothing = 0
    details = []
    for row in rows:
        gold = row["gold"]
        key = match_key(row["line"].lower().strip(), curated)
        found = find(row["line"])
        code = curated[key].get("code") or key if key else found.code
        offered = [] if key or code else [c.code for c in found.candidates]
        hit = bool(set(offered) & set(gold["codes"]))
        if code:
            # A line that could mean several rows is a question; answering it for the person is wrong even if one row fits.
            outcome = "right_rate" if gold["kind"] == "one" and code in gold["codes"] else "wrong_rate"
        elif gold["kind"] == "none":
            outcome = "right_no_rate"
            offered_for_nothing += bool(offered)
        elif gold["kind"] == "choice":
            outcome = "right_offered_to_choose" if hit else "missed"
        else:
            outcome = "one_right_row_only_offered" if hit else "missed"
        counts[outcome] += 1
        details.append({"id": row["id"], "line": row["line"], "outcome": outcome, "rate_from": code, "offered": offered, "gold": gold})
    n = len(rows)
    handled = counts["right_rate"] + counts["right_offered_to_choose"] + counts["right_no_rate"]
    return {
        "lines": n, **counts, "handled_share": round(handled / n, 3), "wrong_rate_share": round(counts["wrong_rate"] / n, 3),
        "no_row_but_something_offered": offered_for_nothing, "details": details,
    }
