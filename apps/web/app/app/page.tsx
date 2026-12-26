import type { Metadata } from "next";
import "../components/landing/pictures.css";
import { PaperFigure, PaperLabel } from "../components/landing/PaperPictures";
import { localisedPublicCopy } from "../components/public/publicCopy";
import { CaseDesk } from "../components/workspace/CaseDesk";
import { requestLanguage, serverT } from "../i18n/server";

export async function generateMetadata(): Promise<Metadata> {
  const { tr } = await serverT();
  return { title: tr("My cases — ArogyaRakshak"), description: tr("Start a case from a hospital bill, insurer letter or prescription, or open one you already have.") };
}

/** My cases. The five papers are drawn here, on the server, so their pictures cost no client JS. */
export default async function WorkspacePage() {
  const c = await localisedPublicCopy(await requestLanguage());
  const p = c.landing.papers;
  return (
    <CaseDesk
      papers={{
        label: p.tablistLabel,
        ids: p.items.map((x) => x.id),
        labels: p.items.map((x) => <PaperLabel key={x.id} item={x} c={c} />),
        panels: p.items.map((x) => <PaperFigure key={x.id} item={x} c={c} />),
      }}
    />
  );
}
