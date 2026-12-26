import { requestLanguage } from "../../i18n/server";
import { moduleHref } from "../../shell/nav";
import { localisedPublicCopy } from "../public/publicCopy";
import { ArrowIcon, Section } from "../public/PublicParts";
import { PaperFigure, PaperLabel } from "./PaperPictures";
import { PictureTabs } from "./PictureTabs";

/** "Which paper do you have?" (Server Component): one picture, one limit and two links per check. */
export async function HomePapers() {
  const c = await localisedPublicCopy(await requestLanguage());
  const p = c.landing.papers;
  return (
    <div id="papers">
      <Section id="lp-papers" kicker={p.kicker} heading={p.heading}>
        <PictureTabs
          prefix="paper"
          className="hp-papers"
          label={p.tablistLabel}
          ids={p.items.map((x) => x.id)}
          labels={p.items.map((x) => (
            <PaperLabel key={x.id} item={x} c={c} />
          ))}
          panels={p.items.map((x) => (
            <PaperFigure
              key={x.id}
              item={x}
              c={c}
              action={
                <a className="btn btn-primary" href={x.id === "bimanyay" ? c.landing.primaryCta.href : moduleHref(x.id)}>
                  {p.start}
                  <span className="sr-only">: {x.paper}</span>
                  <ArrowIcon />
                </a>
              }
            />
          ))}
        />
      </Section>
    </div>
  );
}
