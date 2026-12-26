import { requestLanguage } from "../../i18n/server";
import { localisedPublicCopy } from "../public/publicCopy";
import { ArrowIcon, CtaBand, FaqList, Section } from "../public/PublicParts";

/** The last doubts and the main button, side by side (Server Component; native disclosures). */
export async function HomeQuestions() {
  const c = await localisedPublicCopy(await requestLanguage());
  const l = c.landing.faq;
  const items = l.ids.map((id) => {
    const item = c.faq.find((f) => f.id === id);
    if (!item) throw new Error(`landing FAQ id ${id} is not in the FAQ`);
    return item;
  });
  return (
    <div className="hp-questions">
      <Section id="lp-faq" kicker={l.kicker} heading={l.heading}>
        <FaqList items={items} />
        <p className="pub-note">
          <a className="pub-link" href={l.link.href}>
            {l.link.label}
            <ArrowIcon />
          </a>
        </p>
      </Section>
      <CtaBand id="lp-final" heading={c.landing.finalCta.heading} body={c.landing.finalCta.body} primary={c.landing.primaryCta} />
    </div>
  );
}
