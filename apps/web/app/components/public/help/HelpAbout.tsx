import { ArrowIcon, Section } from "../PublicParts";
import type { PublicCopy, TitledText } from "../copy/types";
import { Row } from "./Row";

/** Why it exists and what it is not, in view; principles, construction and clinical review in closed rows. */
export function HelpAbout({ c }: { c: PublicCopy }) {
  const a = c.about;
  return (
    <div id="about">
      <Section id="help-about" kicker={a.kicker} heading={a.mission.heading} lede={a.lede}>
        <div className="hlp-split">
          <div className="pub-prose">
            {a.mission.body.map((t) => (
              <p key={t}>{t}</p>
            ))}
          </div>
          <section>
            <h3 className="pub-h3">{a.isNot.heading}</h3>
            <ul className="pub-list pub-list-limits">
              {a.isNot.items.map((t) => (
                <li key={t}>{t}</li>
              ))}
            </ul>
          </section>
        </div>
        <div className="hlp-rows">
          <Row id="principles" title={a.principlesHeading}>
            <Notes items={a.principles} />
          </Row>
          <Row id="built" title={a.built.heading}>
            <Notes items={a.built.items} />
          </Row>
          <Row id="review" title={a.review.heading}>
            <p>{a.review.body}</p>
            <a className="pub-link" href={a.review.link.href}>
              {a.review.link.label}
              <ArrowIcon />
            </a>
          </Row>
        </div>
      </Section>
    </div>
  );
}

function Notes({ items }: { items: readonly TitledText[] }) {
  return (
    <ul className="hlp-notes">
      {items.map((i) => (
        <li key={i.title}>
          <h4>{i.title}</h4>
          <p>{i.body}</p>
        </li>
      ))}
    </ul>
  );
}
