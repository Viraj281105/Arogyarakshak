import { requestLanguage } from "../../i18n/server";
import { moduleHref } from "../../shell/nav";
import { localisedPublicCopy } from "../public/publicCopy";
import { platformModuleHref } from "../public/publicNav";
import { ArrowIcon, ModuleMark, Section } from "../public/PublicParts";
import { PictureTabs } from "./PictureTabs";
import { SyntheticPill } from "./parts";
import { AdmissionPaper } from "./papers/AdmissionPaper";
import { BillPaper } from "./papers/BillPaper";
import { MedicinePaper } from "./papers/MedicinePaper";
import { RejectionPaper } from "./papers/RejectionPaper";
import { SchemePaper } from "./papers/SchemePaper";

/** "Which paper do you have?" (Server Component): one picture, one limit and two links per check. */
export async function HomePapers() {
  const c = await localisedPublicCopy(await requestLanguage());
  const p = c.landing.papers;
  const pictures = {
    bimanyay: <RejectionPaper copy={p.bimanyay} letterTitle={c.landing.hero.letterTitle} />,
    billnyay: <BillPaper copy={p.billnyay} />,
    daavisetu: <AdmissionPaper copy={p.daavisetu} />,
    dawacheck: <MedicinePaper copy={p.dawacheck} />,
    schemesetu: <SchemePaper copy={p.schemesetu} />,
  };
  return (
    <div id="papers">
      <Section id="lp-papers" kicker={p.kicker} heading={p.heading}>
        <PictureTabs
          prefix="paper"
          className="hp-papers"
          label={p.tablistLabel}
          ids={p.items.map((x) => x.id)}
          labels={p.items.map((x) => (
            <span key={x.id} className="hp-tile">
              <ModuleMark id={x.id} />
              <span>
                <strong>{x.paper}</strong>
                <small>{c.modules[x.id].name}</small>
              </span>
            </span>
          ))}
          panels={p.items.map((x) => (
            <figure key={x.id} className="hp-picture">
              {pictures[x.id]}
              <figcaption>
                <h3>{x.title}</h3>
                <p className="hp-limit">{x.limit}</p>
                <p className="hp-links">
                  <a className="btn btn-primary" href={x.id === "bimanyay" ? c.landing.primaryCta.href : moduleHref(x.id)}>
                    {p.start}
                    <span className="sr-only">: {x.paper}</span>
                    <ArrowIcon />
                  </a>
                  <a className="pub-link" href={platformModuleHref(x.id)}>
                    {p.sources}
                    <span className="sr-only">: {c.modules[x.id].name}</span>
                  </a>
                  <SyntheticPill>{c.common.synthetic}</SyntheticPill>
                </p>
              </figcaption>
            </figure>
          ))}
        />
      </Section>
    </div>
  );
}
