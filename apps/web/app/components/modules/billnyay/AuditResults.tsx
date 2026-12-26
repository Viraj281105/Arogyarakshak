"use client";

import React, { useEffect, useRef, useState } from "react";
import { Language, translations } from "../../../translations";
import { ExplainTrail } from "../../ExplainTrail";
import { MetricCard } from "../../ui/Badges";
import { StackedBarChart } from "../../ui/Charts";
import type { AuditResponse, AuditResultItem } from "./types";
import { useT } from "../../../i18n/useT";
import { groupLines, isTicked, linesToChoose, linesToCount, type BillQuestion } from "../../../shared/api-client";
import { OperationPackage } from "./OperationPackage";
import { AskList, LetterBar, QUESTIONS, type LetterChoice } from "./AskList";
import { CghsRowPicker, type SaveChoice } from "./CghsRowPicker";
import { HospitalDetails, type SaveHospital } from "./HospitalDetails";
import { LineCountForm, type SaveCount } from "./LineCount";
import { KIND_LABELS, MoneyByKind } from "./MoneyByKind";

const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

/**
 * Where each rupee of the bill falls, from the per-line statuses the server returned.
 * Unlike `potential_savings` (a net figure over compared lines), this keeps a line billed
 * below its reference from hiding another line billed above one.
 */
export function composeAudit(items: AuditResultItem[]) {
  const c = { within: 0, above: 0, bundled: 0, notCompared: 0 };
  for (const row of items) {
    if (!row.benchmarked || row.cghs_benchmark === null) c.notCompared += row.charged;
    else if (row.status === "bundled") c.bundled += row.charged;
    else {
      c.within += Math.min(row.charged, row.cghs_benchmark);
      c.above += Math.max(0, row.charged - row.cghs_benchmark);
    }
  }
  return c;
}

/** One line of the bill with its reference, its status and its "Why am I seeing this?" trail. */
function BillLine({
  row,
  ask,
  answered,
  pct,
  currentLang,
  onChoose,
  onCount,
  letter,
}: {
  row: AuditResultItem;
  ask?: BillQuestion;
  /** The person just answered something about this line, which can move it to another group. */
  answered: boolean;
  pct: (n: number) => string;
  currentLang: Language;
  onChoose?: SaveChoice;
  onCount?: SaveCount;
  letter?: LetterChoice;
}) {
  const tr = useT();
  const t = translations[currentLang].modules.billnyay;
  const benchmarked = row.benchmarked && row.cghs_benchmark !== null;
  const ref = row.cghs_benchmark ?? 0;
  const status = !benchmarked ? "not_benchmarked" : row.status;
  const over = benchmarked && row.status === "overcharged";
  const lineRef = useRef<HTMLLIElement>(null);
  useEffect(() => {
    if (answered) lineRef.current?.focus();
  }, [answered]);
  return (
    <li className="bn-line" ref={lineRef} tabIndex={-1}>
      <div className="bn-line-head">
        <strong className="bn-line-name">{row.item_name}</strong>
        <span className="bn-line-amount code-tabular">{inr(row.charged)}</span>
      </div>
      <div className={`lp-bar lp-bar-${status}`} aria-hidden="true">
        <span className="lp-bar-base" style={{ width: pct(over ? ref : row.charged) }} />
        {over && <span className="lp-bar-excess" style={{ left: pct(ref), width: pct(row.charged - ref) }} />}
        {benchmarked && row.status !== "bundled" && <span className="lp-bar-ref" style={{ left: pct(ref) }} />}
      </div>
      <div className="bn-line-foot">
        <span className="bn-line-ref">
          {benchmarked ? (
            <>
              {t.cghsCol}: <span className="code-tabular">{inr(ref)}</span>
              {row.benchmark_basis && <> · {row.benchmark_basis}</>}
              {over && (
                <>
                  {" · "}
                  <span className="bn-line-excess code-tabular">
                    +{inr(row.charged - ref)} ({row.deviation_percentage}%)
                  </span>
                </>
              )}
            </>
          ) : (
            row.count
              ? tr("The bill does not say how many this line covers, so it is not compared yet.")
              : row.not_benchmarked_reason ? tr(row.not_benchmarked_reason) : t.notBenchmarked
          )}
        </span>
        <span className={`lp-status lp-status-${status}`}>
          {!benchmarked
            ? t.notBenchmarkedBadge
            : row.status === "bundled"
              ? t.bundledBadge
              : row.is_deviation
                ? t.overchargedBadge
                : t.fairBadge}
        </span>
      </div>
      {row.kind && row.kind !== "unsorted" && <p className="bn-line-ref">{tr(KIND_LABELS[row.kind])}</p>}
      {row.read_as && <p className="bn-line-ref">{tr("We read this line as “{text}” in English. If that is wrong, do not rely on what we say about this line.", { text: row.read_as })}</p>}
      {row.cghs_row && (
        <p className="bn-line-ref">{tr("CGHS row {code}: {name}", { code: row.cghs_row.code, name: row.cghs_row.name })}</p>
      )}
      {ask && letter && status === "not_benchmarked" && (
        <div className="bn-line-ask">
          <p>{tr(QUESTIONS.not_benchmarked)}</p>
          <label>
            <input
              type="checkbox"
              aria-label={`${tr("Put this question in the letter")}: ${row.item_name}`}
              checked={isTicked(ask, letter.ticks)}
              disabled={letter.writing}
              onChange={(e) => letter.onTick(ask.id, e.target.checked)}
            />
            {tr("Put this question in the letter")}
          </label>
        </div>
      )}
      {onChoose && <CghsRowPicker line={row} onChoose={onChoose} />}
      {onCount && row.count && <LineCountForm key={row.count.unit} line={row} onCount={onCount} />}
      {row.explanation && <ExplainTrail explanation={row.explanation} lang={currentLang} />}
    </li>
  );
}

/** The lines of one group. It opens by itself only when it is worth a look, and then stays as the person left it. */
function LineGroup({ title, startOpen, children }: { title: string; startOpen: boolean; children: React.ReactNode[] }) {
  const [openAtFirst] = useState(startOpen);
  if (children.length === 0) return null;
  return (
    <details className="bn-group" open={openAtFirst}>
      <summary>{title}</summary>
      <ul className="bn-lines">{children}</ul>
    </details>
  );
}

/** What to ask first, the CGHS audit totals, where the bill's money falls, and every line with its reference,
 *  status and "Why am I seeing this?" trail. An unmatched line is never shown as fair. */
export function AuditResults({
  audit,
  currentLang,
  onChoose,
  onCount,
  onHospital,
  letter,
}: {
  audit: AuditResponse;
  currentLang: Language;
  onChoose?: SaveChoice;
  onCount?: SaveCount;
  onHospital?: SaveHospital;
  letter?: LetterChoice;
}) {
  const tr = useT();
  const t = translations[currentLang].modules.billnyay;
  const c = composeAudit(audit.audit_items);
  const toChoose = onChoose ? linesToChoose(audit.audit_items).length : 0;
  const toCount = onCount ? linesToCount(audit.audit_items).length : 0;
  const scale = Math.max(1, ...audit.audit_items.map((r) => Math.max(r.charged, r.cghs_benchmark ?? 0)));
  const pct = (n: number) => `${((n / scale) * 100).toFixed(2)}%`;
  const groups = groupLines(audit.audit_items);
  // Where a line can still be answered it can move between the groups, so none of them starts closed.
  const [canMove] = useState(() => audit.audit_items.some((r) => r.count || r.candidates?.length));
  const [answered, setAnswered] = useState<string | null>(null);
  const thenFocus = <A,>(save?: (lineId: string, answer: A) => Promise<void>) =>
    save && (async (lineId: string, answer: A) => {
      await save(lineId, answer);
      setAnswered(lineId);
    });
  const lineQuestions = new Map((audit.questions ?? []).filter((q) => q.about === "line").map((q) => [audit.audit_items[q.index], q]));
  const showLine = (row: AuditResultItem, n: number) => (
    <BillLine key={row.line_id ?? n} row={row} ask={lineQuestions.get(row)} answered={!!row.line_id && row.line_id === answered} pct={pct} currentLang={currentLang} onChoose={thenFocus(onChoose)} onCount={thenFocus(onCount)} letter={letter} />
  );
  const segments = [
    { key: "within", label: t.fairBadge, value: c.within },
    { key: "over", label: t.overchargedBadge, value: c.above },
    { key: "bundled", label: tr("Usually included elsewhere"), value: c.bundled },
    { key: "unmatched", label: t.notBenchmarkedBadge, value: c.notCompared },
  ].filter((s) => s.value > 0);

  return (
    <section className="bn-audit" aria-labelledby="bn-audit-title">
      <h3 id="bn-audit-title" className="sr-only">{tr("CGHS audit result")}</h3>

      {audit.audit_items.length > 0 && <AskList audit={audit} letter={letter} />}

      <div className="ws-metric-grid">
        <MetricCard
          label={t.chargedTotal}
          value={inr(audit.total_charged)}
          basis="document"
          source={tr("Lines read from your bill: {count}", { count: audit.audit_items.length })}
        />
        <MetricCard
          label={t.cghsBenchmark}
          value={inr(audit.total_benchmark)}
          basis="estimate"
          source={tr("CGHS rates of 13 October 2025 ({benchmarked_count} line(s) compared, billed {value})", { benchmarked_count: audit.benchmarked_count, value: inr(audit.benchmarked_charged) })}
        />
        <MetricCard
          label={t.potentialSavings}
          value={inr(audit.potential_savings)}
          basis="estimate"
          source={tr("Net difference across compared CGHS lines only")}
        />
      </div>

      <p className="bn-fine">{tr("Compared with CGHS rates effective 13 October 2025. Only lines that match one exact row, or a row you choose, are compared, and implants are extra. CGHS rates apply to CGHS beneficiaries at empanelled hospitals; for other patients they do not cap what a private hospital may charge.")}</p>

      {audit.hospital && <HospitalDetails hospital={audit.hospital} onSave={onHospital} />}

      {audit.total_charged > 0 && segments.length > 0 && (
        <StackedBarChart
          title={tr("Where the {value} falls", { value: inr(audit.total_charged) })}
          source={tr("CGHS rates of 13 October 2025")}
          units={tr("INR")}
          period={tr("This hospital bill")}
          basis="estimate"
          format={inr}
          series={segments.map((s) => ({
            key: s.key,
            label: s.label,
            tone: s.key as "within" | "over" | "bundled" | "unmatched",
          }))}
          rows={[
            {
              label: tr("Total billed"),
              values: Object.fromEntries(segments.map((s) => [s.key, s.value])),
            },
          ]}
        />
      )}

      {/* Coverage disclosure: the patient must be able to see how much of the
          bill was actually compared against a benchmark. */}
      {audit.unmatched_count > 0 && (
        <div className="bn-notice is-warning" role="note">
          {t.unmatchedNotice
            .replace("{count}", String(audit.unmatched_count))
            .replace("{amount}", inr(audit.unmatched_amount))}
        </div>
      )}

      {toChoose > 0 && (
        <div className="bn-notice is-guidance" role="note">
          {tr("{count} line(s) could mean more than one CGHS row. Open each one below and choose, so it can be compared.", { count: toChoose })}
        </div>
      )}

      {toCount > 0 && (
        <div className="bn-notice is-guidance" role="note">
          {tr("Lines that need a number the bill does not state, such as days or visits: {count}. Add it below each one to compare it.", { count: toCount })}
        </div>
      )}

      {audit.audit_items.length > 0 ? (
        <>
          <div className="bn-lines-head">
            <h4>{tr("Every line on the bill")}</h4>
            <span className="timeline-count">{tr("{deviations_count} flagged", { deviations_count: audit.deviations_count })}</span>
          </div>
          <LineGroup title={tr("Above the CGHS rate, or counted in another charge ({count})", { count: groups.above.length })} startOpen>
            {groups.above.map(showLine)}
          </LineGroup>
          <LineGroup title={tr("Compared, and not above the CGHS rate ({count})", { count: groups.within.length })} startOpen={canMove}>
            {groups.within.map(showLine)}
          </LineGroup>
          <LineGroup title={tr("Not compared with a rate ({count})", { count: groups.notCompared.length })} startOpen={canMove || groups.above.length === 0}>
            {groups.notCompared.map(showLine)}
          </LineGroup>
          {letter && (audit.questions?.length ?? 0) > 0 && <LetterBar audit={audit} letter={letter} />}
          <OperationPackage views={audit.packages} />
          <MoneyByKind groups={audit.by_kind} />
        </>
      ) : (
        <div className="bn-notice">{tr("No billing line items were found in the uploaded document for audit comparison.")}</div>
      )}

      {audit.deviations_count > 0 && <div className="bn-notice is-guidance">{t.disputeGrounds}</div>}
    </section>
  );
}
