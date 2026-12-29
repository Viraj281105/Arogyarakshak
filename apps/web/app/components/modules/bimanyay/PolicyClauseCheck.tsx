"use client";

import React, { useEffect, useRef, useState } from "react";
import { StatePanel } from "../../clinical/StatePanel";
import { useT } from "../../../i18n/useT";
import { LETTER_EXTENSIONS, RETRYABLE, type LetterReadError } from "../../../lib/denialLetter";
import {
  CHECK_BY_HAND, checkPolicyFile, clauseFieldValue, findPolicyClause, IN_MY_POLICY, insurersClause, resultSentence, toPolicyError,
  type PolicyClause, type PolicyClauseAnswer,
} from "../../../lib/policyClause";

type Phase =
  | { name: "idle" }
  | { name: "reading" }
  | { name: "error"; error: LetterReadError }
  | { name: "done"; answer: PolicyClauseAnswer; reference: string };

interface Props {
  /** The clause field of the form. */
  clause: string;
  /** The insurer's reason, as the person confirmed or typed it. */
  reason: string;
  /** True when the form's values are saved with a case. */
  savedWithCase: boolean;
  onUse: (clauseField: string) => void;
}

/** "Check this clause in your own policy": the insurer's words beside the policy's (plan item I5, ADR-066). Optional; it fills nothing by itself. */
export const PolicyClauseCheck: React.FC<Props> = ({ clause, reason, savedWithCase, onUse }) => {
  const tr = useT();
  const reference = insurersClause(clause);
  const [file, setFile] = useState<File | null>(null);
  const [phase, setPhase] = useState<Phase>({ name: "idle" });
  const abortRef = useRef<AbortController | null>(null);
  const headingRef = useRef<HTMLHeadingElement>(null);

  useEffect(() => () => abortRef.current?.abort(), []);
  useEffect(() => {
    if (phase.name === "done") headingRef.current?.focus();
  }, [phase]);

  const reading = phase.name === "reading";
  // An answer about a clause that the person has changed since is not shown.
  const done = phase.name === "done" && phase.reference === reference ? phase : null;

  const choose = (picked: File | null) => {
    setFile(picked);
    const problem = picked && checkPolicyFile(picked);
    setPhase(problem ? { name: "error", error: problem } : { name: "idle" });
  };

  const check = async () => {
    if (!file || reading) return;
    const controller = new AbortController();
    abortRef.current = controller;
    setPhase({ name: "reading" });
    try {
      const answer = await findPolicyClause(file, reference, controller.signal);
      if (!controller.signal.aborted) setPhase({ name: "done", answer, reference });
    } catch (e) {
      if (controller.signal.aborted) return;
      setPhase({ name: "error", error: toPolicyError(e) });
    }
  };

  return (
    <section className="bm-group" aria-labelledby="bm-policy-check-title">
      <h4 id="bm-policy-check-title" className="bm-letter-title">{tr("Check this clause in your own policy (optional)")}</h4>
      <p className="bn-fine">
        {tr("The letter names {clause}. Upload your policy wording to read that clause beside what the insurer says.", { clause: reference })}
      </p>
      <div className="ds-field">
        <label className="input-label" htmlFor="bm-policy-file">{tr("Policy wording (PDF, photo or text file)")}</label>
        <input
          id="bm-policy-file"
          type="file"
          className="input-field"
          accept={LETTER_EXTENSIONS.join(",")}
          disabled={reading}
          aria-describedby="bm-policy-keep"
          onChange={(e) => choose(e.target.files?.[0] ?? null)}
        />
        <p id="bm-policy-keep" className="bn-fine">{tr("We do not keep your policy. It is read and then discarded.")}</p>
      </div>
      <div className="ds-form-actions">
        <button type="button" className="btn btn-secondary" onClick={check} disabled={!file || reading || (phase.name === "error" && !RETRYABLE.includes(phase.error.kind))}>
          {reading ? (<><span className="spinner" aria-hidden="true" />{tr("Looking for the clause…")}</>) : tr("Find the clause")}
        </button>
      </div>

      <div aria-live="polite">
        {reading && <StatePanel kind="loading">{tr("Reading your policy. A long file or a photo can take a minute.")}</StatePanel>}
        {phase.name === "error" && (
          <StatePanel kind="error" onRetry={RETRYABLE.includes(phase.error.kind) ? check : undefined} retryLabel={tr("Try again")}>
            {tr(phase.error.message, phase.error.vars)}
          </StatePanel>
        )}
      </div>
      {done && (
        <>
          <h5 ref={headingRef} tabIndex={-1}>{tr("What we found in your policy")}</h5>
          <Answer answer={done.answer} reference={reference} reason={reason} used={clause} savedWithCase={savedWithCase} onUse={onUse} />
        </>
      )}
    </section>
  );
};

type AnswerProps = { answer: PolicyClauseAnswer; reference: string; reason: string; used: string; savedWithCase: boolean; onUse: (value: string) => void };

/** Exported for its tests. */
export function Answer({ answer, reference, reason, used, savedWithCase, onUse }: AnswerProps) {
  const tr = useT();
  const { result } = answer;
  const byHand = (
    <>
      <p>{tr("What to check by hand:")}</p>
      <ul className="bm-deduction-list">{CHECK_BY_HAND.map((item) => <li key={item}>{tr(item)}</li>)}</ul>
    </>
  );
  if (!result) {
    return (
      <>
        <StatePanel kind="warning">{tr("We could not read this file. Try the PDF that the insurer sent you, or a clearer photo.")}</StatePanel>
        {byHand}
      </>
    );
  }
  const clauses = result.clauses ?? [];
  const pages = result.mentioned_on ?? [];
  return (
    <>
      <StatePanel kind={result.status === "found" ? "success" : "warning"}>{tr(resultSentence(result))}</StatePanel>
      {answer.note === "partial" && (
        <p className="bm-fact-warn">{tr("We could read {read} of {total} pages. The clause may also stand on a page we did not read.", { read: answer.pages_read ?? 0, total: answer.pages_total ?? 0 })}</p>
      )}
      {answer.note === "low_quality" && <p className="bm-fact-warn">{tr("The photo was hard to read, so some words may be wrong. Compare each word with your own copy.")}</p>}
      {result.title_not_compared && <p className="bn-fine">{tr("We could not compare the name of the clause in the letter with your policy. Compare it yourself.")}</p>}
      {pages.length > 0 && <p>{tr("Pages of the file to read yourself: {pages}", { pages: pages.join(", ") })}</p>}
      {result.status === "not_found" && byHand}
      {clauses.length > 0 && (
        <div className="ds-grid">
          <div>
            <h6>{tr("What the insurer says")}</h6>
            <p>{reference}</p>
            {reason.trim() && <blockquote className="bm-fact-quote">{reason}</blockquote>}
          </div>
          <div>
            <h6>{tr("What your policy says")}</h6>
            {clauses.map((clause, i) => (
              <FoundClause key={i} index={i} clause={clause} reference={reference} used={used} savedWithCase={savedWithCase} onUse={onUse} />
            ))}
            {(result.more ?? 0) > 0 && <p className="bn-fine">{tr("Further places that are not shown: {count}", { count: result.more ?? 0 })}</p>}
          </div>
        </div>
      )}
    </>
  );
}

type FoundClauseProps = { index: number; clause: PolicyClause; reference: string; used: string; savedWithCase: boolean; onUse: (value: string) => void };

function FoundClause({ index, clause, reference, used, savedWithCase, onUse }: FoundClauseProps) {
  const tr = useT();
  const [checked, setChecked] = useState(false);
  const page = clause.passages[0].page ?? null;
  const value = clauseFieldValue(reference, clause, page === null ? tr(IN_MY_POLICY.noPage) : tr(IN_MY_POLICY.page, { page }));
  const id = `bm-policy-clause-${index}`;
  return (
    <article className="bm-calculation" aria-labelledby={id}>
      <p id={id}><strong>{clause.heading}</strong></p>
      {clause.under && <p className="bn-fine">{tr("It stands under: {heading}", { heading: clause.under })}</p>}
      {clause.passages.map((passage, i) => (
        <figure key={i}>
          <blockquote className="bm-fact-quote" style={{ whiteSpace: "pre-line" }}>{passage.text}</blockquote>
          {passage.page != null && <figcaption className="bn-fine">{tr("Page {page} of the file", { page: passage.page })}</figcaption>}
        </figure>
      ))}
      {clause.end_unsure && <p className="bm-fact-warn">{tr("We are not sure where this clause ends. Read on in your policy.")}</p>}
      {clause.cut_short && <p className="bm-fact-warn">{tr("This clause is long, so only its first part is shown.")}</p>}
      {value && (
        <>
          <p className="bn-fine">{tr("This would go into the clause field, and into your letter to the insurer:")}</p>
          <blockquote className="bm-fact-quote">{value}</blockquote>
          <label className="bm-fact-tick">
            <input type="checkbox" checked={checked} onChange={(e) => setChecked(e.target.checked)} />
            <span>{tr("I compared these words with my policy, and this is the clause the insurer means.")}</span>
          </label>
          {savedWithCase && <p className="bn-fine">{tr("If you use them, these words are saved with your case like the rest of the form. The policy itself is not.")}</p>}
          <button type="button" className="btn btn-secondary" disabled={!checked || used === value} onClick={() => onUse(value)}>
            {tr("Use this clause text")}
          </button>
          <p role="status" className="bn-fine">{used === value ? tr("Added to the clause field of the form.") : ""}</p>
        </>
      )}
    </article>
  );
}
