"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import dynamic from "next/dynamic";
import { useRouter } from "next/navigation";
import { DemoAccountNote } from "../auth/DemoAccountNote";
import { DocumentUploader } from "../DocumentUploader";
import { PictureTabs } from "../landing/PictureTabs";
import { DemoBanner, DemoPill, useDemoStatus } from "../demo/DemoBanner";
import { LazyPanel } from "../LazyPanel";
import { StatePanel } from "../clinical/StatePanel";
import { PageHeader } from "../ui/PageHeader";
import { LoadingState } from "../ui/States";
import { useGuestCases } from "../../hooks/useCases";
import { createCase, uploadDocument } from "../../lib/caseApi";
import { setActiveCase } from "../../lib/caseStore";
import type { DemoScenarioResult } from "../../lib/demo";
import { CASE_PATH, isModuleTab, moduleFromHash, moduleHref } from "../../shell/nav";
import { useHeaderSlot, useLanguage } from "../../shell/ShellProvider";
import { TransitionLink } from "../../shell/TransitionLink";
import { uploadCopy } from "../../lib/uploadCopy";
import { deskCopy, type DeskCopy } from "./deskCopy";
import { OwnedCases, useOwnedCases } from "./OwnedCases";
import { fillCopy } from "./workspaceFormat";

const DemoControls = dynamic(() => import("../demo/DemoControls").then((m) => m.DemoControls), {
  loading: () => <LazyPanel minHeight="3rem" />,
});
// Rare: only a tab that still holds the key of a case from before sign-in was required.
const OlderCases = dynamic(() => import("./OlderCases").then((m) => m.OlderCases), {
  loading: () => <LazyPanel minHeight="8rem" />,
});

/** The five papers: tabs and pictures drawn on the server (app/app/page.tsx). */
export interface DeskPapers {
  label: string;
  ids: readonly string[];
  labels: readonly React.ReactNode[];
  panels: readonly React.ReactNode[];
}

/**
 * My cases (`/app`, signed-in accounts only): the account's cases first (GET /kadi/cases), then
 * "which paper do you have?" with the upload box. A tab that still holds the key of a case started
 * before sign-in was required can move it into the account. Starting a case creates it and opens it
 * in the workspace; the case never goes into the URL.
 */
export function CaseDesk({ papers }: { papers: DeskPapers }) {
  const [lang] = useLanguage();
  const c = deskCopy[lang];
  const upload = uploadCopy[lang];
  const router = useRouter();
  const guests = useGuestCases();
  const owned = useOwnedCases();
  const demoStatus = useDemoStatus();
  useHeaderSlot(useMemo(() => <DemoPill status={demoStatus} />, [demoStatus]));
  const [starting, setStarting] = useState(false);
  const [startError, setStartError] = useState<string | null>(null);

  // Old links (`/app#module-<id>`) open that check on its own page now.
  useEffect(() => {
    const m = moduleFromHash(window.location.hash);
    if (m) router.replace(moduleHref(m));
  }, [router]);

  // The page is drawn once the list has answered, so the browser cannot scroll to #intake-dropzone
  // or #paper-<id> by itself on arrival.
  const arrived = useRef(false);
  useEffect(() => {
    if (owned.loading || arrived.current) return;
    arrived.current = true;
    if (window.location.hash.length > 1) document.getElementById(window.location.hash.slice(1))?.scrollIntoView();
  }, [owned.loading]);

  const open = useCallback(
    (id: string) => {
      setActiveCase({ id, owned: true });
      router.push(CASE_PATH);
    },
    [router],
  );

  const onStart = async (file: File | null, ...[, consent]: [string, boolean]) => {
    if (!file) return setStartError(upload.consentRequired);
    if (!consent) return setStartError(upload.consentRequired);
    setStarting(true);
    setStartError(null);
    try {
      const ref = await createCase(consent);
      setActiveCase({ id: ref.id, owned: ref.owned });
      await uploadDocument(ref, file);
      router.push(CASE_PATH);
    } catch (err) {
      setStartError(fillCopy(c.desk.startFailed, { reason: err instanceof Error ? err.message : "" }));
    } finally {
      setStarting(false);
    }
  };

  // Demo kit: a scenario arrives as an already-processed case in the signed-in account.
  const onScenarioLoaded = (result: DemoScenarioResult) => open(result.case_id);

  return (
    <>
      <div className="lp-backdrop" aria-hidden="true" />
      <div className="container ws-desk">
        <DemoBanner status={demoStatus} />
        <PageHeader
          title={c.desk.title}
          lede={c.desk.lede}
          actions={
            owned.cases.length > 0 && (
              <a className="btn btn-primary" href="#intake-dropzone">
                {c.desk.startAgain}
              </a>
            )
          }
        />
        <DemoAccountNote className="ws-warning" />

        {demoStatus?.demo_mode && <DemoControls status={demoStatus} onScenarioLoaded={onScenarioLoaded} onReset={() => undefined} />}

        {owned.loading ? (
          <LoadingState label={c.desk.loadingCases} minHeight="60vh" />
        ) : (
          <>
            <section className="ws-desk-part" aria-labelledby="ws-cases-title">
              <h2 id="ws-cases-title" className="ws-section-title">
                {c.desk.casesTitle}
              </h2>
              <OwnedCases c={c} lang={lang} owned={owned} onOpen={open} />
              {guests.length > 0 && <OlderCases c={c} guests={guests} />}
            </section>

            <section id="intake-dropzone" className="ws-desk-part" aria-labelledby="ws-start-title">
              <h2 id="ws-start-title" className="ws-section-title">
                {c.desk.startTitle}
              </h2>
              <PictureTabs
                prefix="paper"
                className="hp-papers ws-start"
                {...papers}
                aside={(paper) => (
                  <>
                    <WithoutFile c={c} paper={paper} />
                    {/* Hidden, not removed: a file already chosen survives a look at another paper. */}
                    <div hidden={paper === "schemesetu"}>
                      <DocumentUploader currentLang={lang} onStartAudit={onStart} isProcessing={starting} />
                      {startError && <StatePanel kind="error">{startError}</StatePanel>}
                    </div>
                  </>
                )}
              />
            </section>
          </>
        )}
      </div>
    </>
  );
}

/** Three of the checks also work from typed answers; this is the way there. */
function WithoutFile({ c, paper }: { c: DeskCopy; paper: string }) {
  if (!isModuleTab(paper) || !(paper in c.desk.withoutFile)) return null;
  const { note, link } = c.desk.withoutFile[paper as keyof DeskCopy["desk"]["withoutFile"]];
  return (
    <p className="ws-without-file">
      <span>{note}</span>
      <TransitionLink href={moduleHref(paper)} className={paper === "schemesetu" ? "btn btn-primary" : "btn btn-secondary btn-compact"}>
        {link}
      </TransitionLink>
    </p>
  );
}
