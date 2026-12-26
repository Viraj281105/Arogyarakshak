import type { ModuleTab } from "../../shell/nav";
import type { PublicCopy } from "../public/publicCopy";
import { ModuleMark } from "../public/PublicParts";
import { limitsHref } from "../public/publicNav";
import { SyntheticPill } from "./parts";
import { AdmissionPaper } from "./papers/AdmissionPaper";
import { BillPaper } from "./papers/BillPaper";
import { MedicinePaper } from "./papers/MedicinePaper";
import { RejectionPaper } from "./papers/RejectionPaper";
import { SchemePaper } from "./papers/SchemePaper";

// "Which paper do you have?": the tab and the picture of one paper. Server Components, shared by the
// home page (HomePapers) and My cases (app/app/page.tsx). Styles: pictures.css.

type PaperItem = PublicCopy["landing"]["papers"]["items"][number];

function Picture({ id, c }: { id: ModuleTab; c: PublicCopy }) {
  const p = c.landing.papers;
  switch (id) {
    case "bimanyay":
      return <RejectionPaper copy={p.bimanyay} letterTitle={c.landing.hero.letterTitle} />;
    case "billnyay":
      return <BillPaper copy={p.billnyay} />;
    case "daavisetu":
      return <AdmissionPaper copy={p.daavisetu} />;
    case "dawacheck":
      return <MedicinePaper copy={p.dawacheck} />;
    case "schemesetu":
      return <SchemePaper copy={p.schemesetu} />;
  }
}

/** The paper in plain words, with the name of its check below. */
export function PaperLabel({ item, c }: { item: PaperItem; c: PublicCopy }) {
  return (
    <span className="hp-tile">
      <ModuleMark id={item.id} />
      <span>
        <strong>{item.paper}</strong>
        <small>{c.modules[item.id].name}</small>
      </span>
    </span>
  );
}

/** One picture, the question it answers, one published limit, and where to read the rest. */
export function PaperFigure({ item, c, action }: { item: PaperItem; c: PublicCopy; action?: React.ReactNode }) {
  return (
    <figure className="hp-picture">
      <Picture id={item.id} c={c} />
      <figcaption>
        <h3>{item.title}</h3>
        <p className="hp-limit">{item.limit}</p>
        <p className="hp-links">
          {action}
          <a className="pub-link" href={limitsHref(item.id)}>
            {c.landing.papers.sources}
            <span className="sr-only">: {c.modules[item.id].name}</span>
          </a>
          <SyntheticPill>{c.common.synthetic}</SyntheticPill>
        </p>
      </figcaption>
    </figure>
  );
}
