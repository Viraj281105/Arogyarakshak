"""
What was measured for each module, and what was not (plan item F4, ADR-071).

Nothing is scored here. Figures come from the committed result files. A figure that only stands on a page is copied together with the
words it stands in, and a test looks for those words. A set that was scored once is spent: it is reported with the version that was
scored, never scored again, and never added to another set.
"""

import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from app.evaluation.scored_readers import ROOT, changed_files, scored_readers

UNSEEN_ONCE = "unseen, scored once"
KNOWN = "known data, not an unseen score"
NOT_MEASURED = "not measured"

PLAN = "docs/planning/module-depth-plan.md"
_DOCS = "docs/evaluation/"
_DATA = "data/evaluation/"


@dataclass(frozen=True)
class Limit:
    """One half of a pass mark that was written down before the run."""

    name: str
    value: float
    at_least: Optional[float] = None
    at_most: Optional[float] = None

    def holds(self) -> bool:
        return (self.at_least is None or self.value >= self.at_least) and (self.at_most is None or self.value <= self.at_most)



def is_met(limits: Tuple[Limit, ...]) -> Optional[bool]:
    return all(limit.holds() for limit in limits) if limits else None


@dataclass(frozen=True)
class Measurement:
    key: str
    module: str
    what: str
    standing: str
    figures: Tuple[str, ...] = ()
    items: str = ""
    origin: str = ""  # "invented" or "real"
    data_set: Optional[str] = None  # the file; None when a script makes the documents
    scored: str = ""
    reader: str = ""  # the version that was scored
    reader_key: Optional[str] = None  # its files, in scored_readers.json
    declared_changed: Optional[bool] = None  # only where the files were not recorded
    limits: Tuple[Limit, ...] = ()
    pass_mark: str = "none fixed before the run"
    result_file: Optional[str] = None
    quotes: Tuple[Tuple[str, str], ...] = ()  # (page, words that must stand there) for figures copied by hand
    note: str = ""
    gap: str = ""  # what is missing, for "not measured"

    def __post_init__(self) -> None:
        if self.standing not in (UNSEEN_ONCE, KNOWN, NOT_MEASURED):
            raise ValueError(f"{self.key}: unknown standing {self.standing!r}")
        if self.standing == NOT_MEASURED:
            if self.figures or self.limits or not self.gap:
                raise ValueError(f"{self.key}: a missing measurement has no figure and says what is missing")
        elif not (self.figures and self.items and self.origin and self.scored and self.reader and self.result_file):
            raise ValueError(f"{self.key}: a figure needs its data, its date, its version and its result file")
        if self.standing == KNOWN and self.limits:
            raise ValueError(f"{self.key}: a pass mark is for unseen data")

    @property
    def met(self) -> Optional[bool]:
        return is_met(self.limits)

    @property
    def changed_files(self) -> List[str]:
        return changed_files(scored_readers()[self.reader_key]) if self.reader_key else []

    @property
    def changed_since(self) -> Optional[bool]:
        """None: not tracked."""
        return bool(self.changed_files) if self.reader_key else self.declared_changed


def _read(name: str) -> Any:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def _pct(value: float) -> str:
    return f"{100 * value:.1f}%"


def _missing(key: str, module: str, what: str, gap: str) -> Measurement:
    return Measurement(key=key, module=module, what=what, standing=NOT_MEASURED, gap=gap)


# --- Kadi ------------------------------------------------------------------------------------------------------------
_NOT_BLIND = "The writer of the letters also knew the rules."
_BLIND = "Written by a model agent that was told not to open the reader."
_THREE_AUTHORS = "Written by three model agents apart from each other. The rules had been built on earlier letters from the same kind of author."
# set, day, commit that was scored, was a pass mark named, remark
_LETTER_SETS: Tuple[Tuple[str, str, str, str, str], ...] = (
    ("heldout11", "2026-12-28", "55955a0", "fixed", _THREE_AUTHORS + " 95% interval: recall 79.7% to 88.6%, wrong values 0.7% to 3.6%."),
    ("heldout10", "2026-12-27", "60a02bd", "fixed", _THREE_AUTHORS),
    ("heldout9", "2026-12-27", "5d5f1ab", "fixed", _THREE_AUTHORS),
    ("heldout8", "2026-12-19", "d087e43", "proposed", _BLIND + " It read more of the set's description than it was told to."),
    ("heldout7", "2026-12-17", "cfccb2c", "", _BLIND),
    ("heldout6", "2026-12-17", "a6abe23", "", _BLIND),
    ("heldout5", "2026-12-17", "5060408", "", _BLIND),
    ("heldout4", "2026-12-16", "97c8f22", "", _BLIND + " Up to 3 of the 9 wrong values may be faults of the labels."),
    ("heldout3", "2026-12-15", "7e5a64b", "", _NOT_BLIND + " The page names no commit; this is the last one before the result."),
    ("heldout2", "2026-12-13", "3237e79", "", _NOT_BLIND),
    ("heldout", "2026-12-13", "7ee007f", "", _NOT_BLIND),
)


def _letter_sets() -> List[Measurement]:
    out = []
    for name, day, commit, mark, note in _LETTER_SETS:
        file = f"{_DOCS}denial-letters-{name}-result.json"
        saved = _read(file)
        overall = saved.get("result", saved)["overall"]
        letters = saved.get("result", saved)["letters"]
        # From the counts: the rates in the file are rounded, and rounding twice gives another figure than the page.
        recall = overall["correct"] / (overall["correct"] + overall["wrong"] + overall["missed"])
        wrong = (overall["wrong"] + overall["spurious"]) / overall["letters"]
        number = name.removeprefix("heldout") or "1"
        out.append(Measurement(
            key=f"letters_{name}", module="kadi", what=f"Rejection letter reader, set {number} (nine facts, typed text)", standing=UNSEEN_ONCE,
            figures=(f"recall {_pct(recall)}", f"wrong values {_pct(wrong)}"),
            items=f"{letters} letters, {overall['letters']} facts", origin="invented", data_set=f"{_DATA}denial_letters_{name}_synthetic.jsonl",
            scored=day, reader=commit, reader_key=f"letter_reader@{commit}",
            limits=(Limit("recall", recall, at_least=0.80), Limit("wrong values", wrong, at_most=0.03)) if mark else (),
            pass_mark={"fixed": "recall at least 80%, wrong values at most 3%",
                       "proposed": "recall at least 80%, wrong values at most 3% (only proposed at the time)"}.get(mark, "none named for this run"),
            result_file=file, note=note,
        ))
    return out


def _photographed_letters() -> List[Measurement]:
    page = _DOCS + "denial-letters.md"
    return [
        Measurement(
            key="letters_photographed_en", module="kadi", what="Rejection letter reader, English scans and photos", standing=KNOWN,
            figures=("scan: recall 48%, wrong values 28.3%", "photo: recall 50%, wrong values 19.6%"), items="15 generated letters of each kind", origin="invented",
            scored="2026-12-15", reader="79e04f5", reader_key="letter_reader@79e04f5", result_file=page,
            quotes=((page, "On all 15 letters per kind after the changes: scan 28.3% wrong, recall 48%; photo 19.6% wrong, recall 50%."),),
            note="The rules were changed on these letters. Not repeated with the present reader.",
        ),
        Measurement(
            key="letters_photographed_hi_mr", module="kadi", what="Rejection letter reader, Hindi and Marathi scans and photos", standing=KNOWN,
            figures=("Hindi scan 12 right, 13 wrong", "Hindi photo 13, 5", "Marathi scan 17, 11", "Marathi photo 16, 10"),
            items="8 generated letters of each kind, about 47 facts", origin="invented", scored="2026-12-15", reader="97c8f22", reader_key="letter_reader@97c8f22", result_file=page,
            quotes=((page, "| Hindi scan | 0 / 0 | 6 / 12 | 12 / 13 |"), (page, "| Hindi photo | 0 / 0 | 11 / 5 | 13 / 5 |"),
                    (page, "| Marathi scan | 0 / 0 | 14 / 8 | 17 / 11 |"), (page, "| Marathi photo | 0 / 0 | 13 / 8 | 16 / 10 |")),
            note="The rules were changed on these letters. Not repeated with the present reader.",
        ),
    ]


_PAPERS: Tuple[Tuple[str, str], ...] = (("policy_schedule", "policy schedules"), ("discharge_summary", "discharge summaries"), ("prescription", "printed prescriptions"))


def _case_papers() -> List[Measurement]:
    """The second set first: it met the readers after the first set had shown their faults."""
    out = []
    for name, number in (("test2", "second"), ("test1", "first")):
        file = f"{_DOCS}case-documents-{name}-result.json"
        saved = _read(file)
        for kind, what in _PAPERS:
            result = saved["result"][kind]
            counts, lines = result["counts"], result["lines"]
            figures = [f"recall {_pct(counts['correct'] / result['stated'])}", f"wrong values {_pct((counts['wrong'] + counts['spurious']) / sum(counts.values()))}"]
            if kind == "prescription":
                figures += [f"medicine lines right {_pct(lines['right'] / lines['gold'])}", f"lines left out {lines['dropped']}"]
            out.append(Measurement(
                key=f"papers_{kind}_{name}", module="kadi", what=f"Reader of {what}, {number} set (typed text)", standing=UNSEEN_ONCE, figures=tuple(figures),
                items=f"{result['documents']} papers, {sum(counts.values())} fields" + (f", {lines['gold']} lines" if lines["gold"] else ""), origin="invented",
                data_set=saved["set"], scored=saved["scored_on"], reader=saved["reader_commit"], reader_key=f"case_papers@{saved['reader_commit']}", result_file=file,
                note="The writer of the papers also wrote the reader. The rules were changed after this score.",
            ))
    return out


def _masking() -> Measurement:
    file = _DOCS + "masking-heldout-result.json"
    saved = _read(file)
    after, counts = saved["after"], saved["after"]["by_group"]["all"]
    return Measurement(
        key="masking", module="kadi", what="Masking of personal details", standing=UNSEEN_ONCE,
        figures=(f"missed {_pct(after['miss_rate'])}", f"needed content lost {_pct(after['loss_rate'])}"),
        items=f"{after['documents']} documents, {counts['identifiers']} personal details, {counts['keep']} things to keep", origin="invented", data_set=saved["set"],
        scored=saved["scored_on"], reader=saved["rules_commit"], reader_key=f"masking@{saved['rules_commit']}",
        limits=(Limit("missed", after["miss_rate"], at_most=0.05), Limit("lost", after["loss_rate"], at_most=0.02)),
        pass_mark="missed at most 5%, lost at most 2%", result_file=file,
        note="Masking lowers what leaves the server. It does not make a document anonymous.",
    )


def _masking_after_the_score() -> Measurement:
    page = _DOCS + "masking.md"
    return Measurement(
        key="masking_after_the_score", module="kadi", what="Masking of personal details, rules changed after the score", standing=KNOWN,
        figures=("missed 9.0% (46 of 513)", "needed content lost 0"), items="the same 36 documents", origin="invented", data_set=_DATA + "masking_heldout_synthetic.jsonl",
        scored="2026-12-28", reader="99cb52c", reader_key="masking@99cb52c", result_file=page,
        quotes=((page, "On the same documents the masking now misses 46 of 513 (9.0%) and loses nothing. **This is not a score:**"),),
        note="The rules were changed after these documents were read. Even so the limit of 5% is not reached. An unseen score needs a new set (K5b).",
    )


def _bill_reading(name: str, day: str, commit: str, file: str, note: str) -> Measurement:
    summary = _read(file)["summary"]
    lines, read, wrong = (sum(kind[key] for kind in summary) for key in ("lines", "read", "wrong_amount"))
    weakest = min(summary, key=lambda kind: kind["share_read"])
    return Measurement(
        key=f"bill_reading_{name}", module="kadi", what=f"Hospital bill reader, {note}", standing=UNSEEN_ONCE,
        figures=(f"lines read {_pct(read / lines)} ({read} of {lines})", f"wrong amounts {wrong}", f"weakest kind: {weakest['kind']}, {weakest['share_read']:.1f}%"),
        items=f"{sum(kind['bills'] for kind in summary)} bills of {len(summary)} kinds, {lines} lines", origin="invented", scored=day, reader=commit,
        reader_key=f"bill_reader@{commit}", result_file=file,
        note="English only. The bills come from scripts/synthetic_corpus/bill_formats.py. The commit holds the reader together with its result.",
    )


def _baseline(module: str, key: str, what: str, figures: Tuple[Tuple[str, str], ...], counts: Tuple[Tuple[str, str], ...], data: str, note: str = "") -> Measurement:
    file = "apps/api/app/evaluation/baseline/phase4_baseline.json"
    saved = _read(file)
    return Measurement(
        key=key, module=module, what=what, standing=KNOWN,
        figures=tuple(f"{name} {_pct(saved['metrics'][path]['value'])}" for name, path in figures),
        items=", ".join(f"{saved['counts'][path]} {name}" for name, path in counts), origin="invented", data_set=_DATA + data,
        scored="on every pull request", reader="the present code", result_file=file,
        note=("A floor: below it the check fails, and the code may do better. " + note).strip(),
    )


def _held_back_questions() -> Measurement:
    file = _DOCS + "retrieval_results.json"
    held = _read(file)["heldout"]
    return Measurement(
        key="retrieval_held_back", module="kadi", what="Finding the right passage, questions not used for tuning", standing=KNOWN,
        figures=(f"right passage among the first three {_pct(held['hit_rate_at_3'])}", f"rightly no answer {_pct(held['abstention_rate'])}"),
        items=f"{held['queries']} questions, {held['unanswerable']} of them without an answer", origin="invented", data_set=_DATA + "retrieval_heldout_synthetic.jsonl",
        scored="at every change of the search", reader="the present code", result_file=file,
        note="Unseen at the first run only; run again since. One author wrote the questions and the search.",
    )


def _kadi() -> List[Measurement]:
    page = _DOCS + "entity-resolution.md"
    return [
        *_letter_sets(), *_photographed_letters(), *_case_papers(), _masking(), _masking_after_the_score(),
        _bill_reading("codes", "2026-12-26", "6517897", _DOCS + "bill-reading-codes-result.json", "second set (item codes)"),
        _bill_reading("first", "2026-12-26", "2a65ea4", _DOCS + "bill-reading-result.json", "first set (scans, columns, photos)"),
        Measurement(
            key="entity_matching_hard", module="kadi", what="Telling alike names apart, harder pairs (no language model)", standing=UNSEEN_ONCE,
            figures=("different things joined 0 of 60", "one thing joined without asking 17 of 18"), items="78 pairs", origin="invented",
            data_set=_DATA + "entity_pairs_hard_heldout2_synthetic.jsonl", scored="2027-01-02", reader="252a955", reader_key="entity_matching@252a955",
            limits=(Limit("different things joined", 0 / 60, at_most=0),), pass_mark="no two different things joined", result_file=page,
            quotes=((page, "| **second unseen set, scored once** | 60 | 8 | **0** | 18 | 18 | 17 | 1 | 0 |"),
                    (page, "**The first unseen half missed it by one**")),
            note="A first unseen half had 1 of 65 and led to a fix; this set was written before that fix. One author wrote the pairs, the labels and the matcher. "
                 "0 of 60 still allows a true rate of up to about 5%.",
        ),
        Measurement(
            key="entity_matching", module="kadi", what="Matching two names of one thing (no language model)", standing=KNOWN,
            figures=("merges that were right 100.0%", "true pairs merged 67.8%", "false merges 0"), items="100 pairs", origin="invented",
            data_set="packages/kadi/tests/fixtures/entity_pairs_curated_synthetic.jsonl", scored="2027-01-02", reader="252a955", reader_key="entity_matching@252a955", result_file=page,
            quotes=((page, "| lexical + phonetic, 2027-01-02 | 1.000 | 0.678 | 0.808 | 0.780 | 0 | 13 |"),), note="The matcher was built on these pairs.",
        ),
        _baseline("kadi", "bill_items_offline", "Bill lines in plain text, without a language model", (("lines F1", "pea.all_items.f1"),), (("bills", "pea.bills"),), "pea_synthetic.jsonl"),
        _baseline("kadi", "retrieval", "Finding the right passage", (("right passage among the first three", "retrieval.at_k.3.hit_rate"),), (("questions", "retrieval.queries"),),
                  "retrieval_queries_synthetic.jsonl", "The limits of the search were chosen on these questions."),
        _held_back_questions(),
        _missing("letters_real", "kadi", "Rejection letter reader on real letters", "No real letter has been read. Needs letters with the owners' consent (I10, issue 186)."),
        _missing("bills_real", "kadi", "Hospital bill reader on real bills", "No real bill has been tried."),
        _missing("bills_hi_mr", "kadi", "Hospital bill reader on Hindi and Marathi bills", "All measured bills are in English."),
        _missing("papers_photographed", "kadi", "Policy schedules, discharge summaries and prescriptions as scans or photos", "Only typed text was scored. Handwriting is not read."),
    ]


# --- BillNyay --------------------------------------------------------------------------------------------------------
def _billnyay() -> List[Measurement]:
    lines, letters = _DOCS + "cghs-full-list.md", _DOCS + "letter-figures.md"
    return [
        Measurement(
            key="cghs_matching", module="billnyay", what="Bill line to CGHS rate", standing=UNSEEN_ONCE,
            figures=("handled 98.2% (108 of 110)", "wrong rate without asking 0 of 110"), items="110 bill lines", origin="invented",
            data_set=_DATA + "bill_lines_heldout_synthetic.jsonl", scored="2026-12-22", reader="bfc29df", reader_key="cghs_matcher@bfc29df",
            limits=(Limit("handled", 108 / 110, at_least=0.60), Limit("wrong rate", 0 / 110, at_most=0.01)),
            pass_mark="handled at least 60%, wrong rate at most 1%", result_file=lines,
            quotes=((lines, "| Wrong rate without asking | **0 of 110** | at most 1% |"), (lines, "| Handled | **108 of 110 (98.2%)** | at least 60% |")),
            note="Single lines, not whole bills. One author wrote the lines, the labels and the matcher. 0 of 110 still allows a true rate of up to about 3%. "
                 "On 2026-12-28 the only change since was a remark inside cghs_rates.json.",
        ),
        Measurement(
            key="letter_figures", module="billnyay", what="Letters of the language model: figures without a source", standing=UNSEEN_ONCE,
            figures=("in drafts 0 of 8", "in letters received 0 of 7"), items="8 cases", origin="invented", data_set=_DATA + "letter_cases_synthetic.jsonl",
            scored="2026-12-26", reader="frozen code, SHA-256 207ad841…", declared_changed=True, limits=(Limit("letters with a figure without a source", 0, at_most=0),),
            pass_mark="no figure without a source, no amount beside another line's item", result_file=letters,
            quotes=((letters, "| **held-back, once** | 8 | 7 | **0 of 8** | **0 of 7** |"),
                    (letters, "The held-back cases were not drafted again, so this fix has no unseen measurement.")),
            note="The check sees figures only. All 3 Hindi and Marathi letters stated an IRDAI rule backwards; that was fixed afterwards. No lawyer has read the letters. "
                 "The amount beside the wrong item was checked by reading, not by the script.",
        ),
        _baseline("billnyay", "cghs_names_known", "Bill line to the 48 hand-picked CGHS names", (("right", "bma.accuracy"),), (("lines", "bma.rows"),), "bma_synthetic.jsonl"),
        _baseline("billnyay", "bill_anomalies_known", "Finding lines that are charged too high", (("lines F1", "anomaly.line_level.f1"),), (("bills", "anomaly.bills"), ("lines", "anomaly.lines")),
                  "billing_anomaly_synthetic.jsonl"),
        _missing("whole_bills", "billnyay", "Whole bills, from the file to the rate", "Reading and matching were measured apart, on different invented lines. No real bill has been tried."),
    ]


# --- BimaNyay --------------------------------------------------------------------------------------------------------
def _settlement() -> List[Measurement]:
    file = _DOCS + "settlement-explainer-result.json"
    cells = _read(file)["cells"]
    out = []
    for key, what, rate in (("right", "all bill lines in the right group", 0.0), ("wrong", "one bill line in ten in the wrong group", 0.1)):
        mine = [cell for cell in cells if cell["wrong_category_rate"] == rate]
        worst = {name: max(cell[name] for cell in mine) for name in ("true_combination_missing", "median_combinations_listed", "unknown_rule_explained_without_warning")}
        missing, listed, unknown = worst.values()
        out.append(Measurement(
            key=f"settlement_{key}", module="bimanyay", what=f"Prototype, not in the app: which rules explain a part payment, {what}", standing=UNSEEN_ONCE,
            figures=(f"true answer missing {_pct(missing)}", f"answers listed {listed:g}", f"unknown rule explained without a warning {_pct(unknown)}"),
            items=f"{sum(cell['bills'] for cell in mine)} cuts from known rules and as many from unknown ones; the worst of {len(mine)} conditions is shown", origin="invented",
            scored="2026-12-22", reader="f621531", reader_key="settlement_explainer@f621531",
            limits=(Limit("missing", missing, at_most=0.20), Limit("listed", listed, at_most=3), Limit("unknown", unknown, at_most=0.10)),
            pass_mark="missing at most 20%, listed at most 3, unknown at most 10%", result_file=file,
            note="The generator and the solver have the same author and nearly the same rules. On 2026-12-28 the only change since was the wording of a question.",
        ))
    return out


def _bimanyay() -> List[Measurement]:
    return [
        _baseline("bimanyay", "rules_known", "Rules against the team's own answers", (("fully agree", "crma.crma"),), (("cases", "crma.scenarios"),), "crma_synthetic.jsonl",
                  "The answers are the team's own and no lawyer has checked them. Most agreements are cases where the rules only ask for more information (docs/evaluation/denial-rule-misses.md)."),
        _baseline("bimanyay", "letters_known", "Appeal letters: parts a letter should have", (("mean score", "appeal.mean_score"),), (("letters", "appeal.letters"),), "crma_synthetic.jsonl"),
        *_settlement(),
        _missing("rules_unseen", "bimanyay", "Rules on cases nobody here has written", "There is no unseen set of cases, and no practitioner has checked the rules (I9)."),
        _missing("part_payment", "bimanyay", "Part payment from the limits in the policy (the tool in the app)", "Tested on invented bills only; there is no score."),
    ]


# --- The other modules -----------------------------------------------------------------------------------------------
def _medicine_packs() -> List[Measurement]:
    """The second set first: it met the reader after the first set had shown its faults."""
    out = []
    for name, number in (("test2", "second"), ("test1", "first")):
        file = f"{_DOCS}medicine-packs-{name}-result.json"
        saved = _read(file)
        for kind, what, recall, wrong in (("typed", "typed text", 0.80, 0), ("drawn", "drawn pictures", 0.65, 1)):
            result = saved[kind]
            packs = len(result["wrong_medicine"])
            out.append(Measurement(
                key=f"medicine_packs_{name}_{kind}", module="dawacheck", what=f"Reader of medicine packs, {number} set ({what})", standing=UNSEEN_ONCE,
                figures=(f"recall {_pct(result['recall'])}", f"wrong values {_pct(result['wrong_value_rate'])}", f"packs with a wrong name or strength {packs} of {result['packs']}"),
                items=f"{result['packs']} packs, {result['stated']} values", origin="invented", data_set=saved["set"], scored=saved["scored_on"], reader=saved["reader_commit"],
                reader_key=f"medicine_packs@{saved['reader_commit']}", limits=(Limit("recall", result["recall"], at_least=recall), Limit("wrong medicine", packs, at_most=wrong)),
                pass_mark=f"recall at least {recall:.0%}, at most {wrong} packs with a wrong name or strength", result_file=file,
                note="The writer of the packs also wrote the reader. The rules were changed after this score. The person confirms every value before it is compared.",
            ))
    return out


def _others() -> List[Measurement]:
    return [
        _baseline("dawacheck", "medicines_known", "Medicine name to NPPA ceiling", (("right", "dawacheck.accuracy"),), (("names", "dawacheck.rows"),), "dawacheck_mapping_synthetic.jsonl",
                  "The names were written for the few medicines in the table, so this does not say how many common medicines are found."),
        _missing("medicines_unseen", "dawacheck", "Scheduled medicines from an unseen list", "There is no unseen list yet (M8)."),
        _missing("medicine_photos", "dawacheck", "Photos of real strips and of prescriptions", "Only drawn pictures of invented packs were scored (M8)."),
        *_medicine_packs(),
        _missing("households_unseen", "schemesetu", "Eligibility for unseen households", "There is no unseen set of household profiles yet."),
        _missing("admissions_unseen", "daavisetu", "Pre-authorisation package for unseen admissions", "No billing-desk person has looked at one."),
    ]


def measurements() -> List[Measurement]:
    return [*_billnyay(), *_bimanyay(), *_kadi(), *_others()]


@dataclass(frozen=True)
class PlanMark:
    """A module's pass mark in the plan, and the measurement that comes closest to it (None: there is none)."""

    module: str
    text: str
    measured_by: Optional[str]
    gap: str = ""
    quotes: Tuple[str, ...] = ()


PLAN_MARKS: Tuple[PlanMark, ...] = (
    PlanMark("billnyay", "Unseen bills: at least 60% of lines get a rate or a correct \"no single rate\", at most 1% get a wrong rate", "cghs_matching",
             "Measured on single lines, not on bills.", ("at least 60% of lines get either a rate or a correct \"no single CGHS rate\", and at most 1% get the wrong rate",)),
    PlanMark("bimanyay", "Unseen letters: recall at least 80%, wrong values at most 3%", "letters_heldout11",
             "The plan also asks for a practitioner to review every rejection type; nobody has.", ("held-out letter reading recall 80% and wrong-value rate 3% or lower",)),
    PlanMark("kadi", "Unseen documents: at most 5% of personal details missed, at most 2% of needed content lost", "masking", "No unseen score for the rules as they are now (K5b).", ("Missed at most 5%, lost at most 2%",)),
    PlanMark("dawacheck", "Unseen list: at least 90% of scheduled medicines found, no wrong medicine", None, "There is no unseen list yet.",
             ("at least 90% of scheduled medicines in an unseen list resolve; wrong medicine zero",)),
    PlanMark("schemesetu", "Unseen households: no wrong \"eligible\" or \"not eligible\"", None, "There is no unseen set yet.",
             ("an unseen set of household profiles gets no wrong \"eligible\" or \"not eligible\"",)),
    PlanMark("daavisetu", "Unseen admissions: a billing-desk reviewer accepts the package without adding a field", None, "There is no reviewer yet.",
             ("a billing-desk reviewer accepts the package for an unseen set of admissions without adding a field",)),
)

# Result files in docs/evaluation that are not an accuracy figure, each with the reason.
NOT_ACCURACY_FILES: Dict[str, str] = {
    f"{_DOCS}{name}.json": "speed and stability under load. Its figures for reading letters come from generated letters the rules were made with; the rows on scans and photos are newer"
    for name in ("stress-load-heavy", "stress-load-standard", "stress-smoke")
}
