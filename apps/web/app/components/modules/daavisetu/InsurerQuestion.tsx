"use client";

import React, { useState } from "react";
import { msg } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import { apiErrorMessage, apiFetch } from "../../../lib/apiFetch";
import { caseAuthHeaders } from "../../../hooks/useApi";
import { StatePanel } from "../../clinical/StatePanel";

type Topic = "policy" | "hospital" | "diagnosis" | "why_treatment" | "history" | "reports" | "cost";
interface Reply {
  topics: Topic[];
  answers: {
    topic: Topic;
    details: { label: string; value: string }[];
    missing: string[];
    documents: { label: string; found: boolean }[];
    doctor_must_answer: boolean;
    hospital_must_add: string | null;
  }[];
  draft: string;
}

const TOPICS: [Topic, string][] = [
  ["policy", msg("Patient or policy details")],
  ["hospital", msg("The hospital")],
  ["diagnosis", msg("What the illness is")],
  ["why_treatment", msg("Why this treatment is needed")],
  ["history", msg("Past illness or treatment")],
  ["reports", msg("Test reports")],
  ["cost", msg("The cost")],
];
const TOPIC_LABEL = Object.fromEntries(TOPICS) as Record<Topic, string>;

/** Lists what answers the insurer's question and drafts a reply for the hospital desk. Sends nothing. */
export function InsurerQuestion({ caseId, caseToken }: { caseId: string; caseToken?: string }) {
  const tr = useT();
  const [question, setQuestion] = useState("");
  const [topics, setTopics] = useState<Topic[]>([]);
  const [reply, setReply] = useState<Reply | null>(null);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const ask = async () => {
    setBusy(true);
    setError(null);
    setCopied(false);
    try {
      const res = await apiFetch(`/api/v1/daavisetu/cases/${caseId}/claim/question`, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...caseAuthHeaders(caseToken) },
        body: JSON.stringify({ question: question.trim(), ...(topics.length > 0 ? { topics } : {}) }),
      });
      if (!res.ok) throw new Error(await apiErrorMessage(res));
      const answer = (await res.json()) as Reply;
      setReply(answer);
      setTopics(answer.topics);
      setDraft(answer.draft);
    } catch (e) {
      setError(e instanceof Error ? e.message : "");
    } finally {
      setBusy(false);
    }
  };

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(draft);
      setCopied(true);
    } catch {
      setError(tr("Could not copy to the clipboard."));
    }
  };

  return (
    <div className="ds-after">
      <label className="input-label" htmlFor="ds-question">{tr("What did the insurer or TPA ask?")}</label>
      <textarea
        id="ds-question" className="textarea-field" rows={3} maxLength={2000} value={question} aria-describedby="ds-question-note"
        onChange={(e) => {
          setQuestion(e.target.value);
          // Topics that came from the old wording must not answer a new question.
          if (reply) { setReply(null); setTopics([]); }
        }}
      />
      <p id="ds-question-note" className="ds-hint">{tr("Type it in their words. It is not saved, and nothing is sent.")}</p>
      <fieldset className="ds-topics">
        <legend className="input-label">{tr("What is it about? Leave empty to let the app suggest it.")}</legend>
        {TOPICS.map(([topic, label]) => (
          <label key={topic}>
            <input
              type="checkbox" checked={topics.includes(topic)}
              onChange={(e) => setTopics((now) => (e.target.checked ? [...now, topic] : now.filter((x) => x !== topic)))}
            />{" "}{tr(label)}
          </label>
        ))}
      </fieldset>
      <button type="button" className="btn btn-primary" disabled={busy || (!question.trim() && topics.length === 0)} onClick={() => void ask()}>
        {busy ? tr("Drafting…") : tr("Draft a reply")}
      </button>
      {error && <StatePanel kind="error">{tr("Could not draft the reply: {error}", { error })}</StatePanel>}
      {reply && (
        <div role="status">
          {reply.answers.length === 0 && <p>{tr("The app could not tell what this is about. Pick a topic above, or write the answer in the draft yourself.")}</p>}
          {reply.answers.map((a) => (
            <div key={a.topic} className="ds-answer">
              <strong>{tr(TOPIC_LABEL[a.topic])}</strong>
              <ul>
                {a.details.map((d) => <li key={d.label}>{tr("Confirmed by you: {value}", { value: d.value })}</li>)}
                {a.missing.length > 0 && <li>{tr("Some details are not confirmed yet. Fill them in the draft.")}</li>}
                {a.documents.map((d) => (
                  <li key={d.label}>
                    {d.found
                      ? tr("{document}: your uploads mention this. Check that you have it, and attach it.", { document: d.label })
                      : tr("{document}: not seen in your uploads. Ask the hospital for it.", { document: d.label })}
                  </li>
                ))}
                {a.hospital_must_add && <li>{tr("The hospital must add a break-up of the cost.")}</li>}
                {a.doctor_must_answer && <li>{tr("Only the treating doctor can answer this. Ask for a signed note.")}</li>}
              </ul>
            </div>
          ))}
          <label className="input-label" htmlFor="ds-reply">{tr("Draft for the hospital's insurance desk (in English)")}</label>
          <textarea id="ds-reply" className="textarea-field" rows={14} value={draft} onChange={(e) => setDraft(e.target.value)} />
          <p className="ds-hint">{tr("Read it, complete it, and give it to the hospital desk. They send it to the insurer.")}</p>
          <button type="button" className="btn btn-secondary" onClick={() => void copy()}>{copied ? tr("Copied") : tr("Copy the draft")}</button>
        </div>
      )}
    </div>
  );
}
