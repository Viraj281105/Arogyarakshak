import { HelpSearch } from "../HelpSearch";
import { ArrowIcon, ModuleMark, Section } from "../PublicParts";
import type { PublicCopy } from "../copy/types";
import { Row } from "./Row";

/** Questions first: the searchable list, then what to have ready for each check. */
export function HelpAsk({ c }: { c: PublicCopy }) {
  const h = c.help;
  return (
    <div id="ask">
      <Section id="help-faq" heading={h.faqHeading}>
        <HelpSearch items={c.faq} labels={h.search} />
        <div className="hlp-rows">
          <Row id="ready" title={h.guidesHeading} note={h.guidesNote}>
            <ul className="hlp-ready">
              {h.guides.map((g) => {
                const m = c.modules[g.id];
                return (
                  <li key={g.id} data-module={g.id}>
                    <div className="hlp-ready-head">
                      <ModuleMark id={g.id} />
                      <h3>
                        {m.role}
                        <small>{m.name}</small>
                      </h3>
                    </div>
                    <ul className="pub-list">
                      {g.ready.map((r) => (
                        <li key={r}>{r}</li>
                      ))}
                    </ul>
                    <a className="pub-link" href={m.cta.href}>
                      {g.where}
                      <ArrowIcon />
                    </a>
                  </li>
                );
              })}
            </ul>
          </Row>
        </div>
      </Section>
    </div>
  );
}
