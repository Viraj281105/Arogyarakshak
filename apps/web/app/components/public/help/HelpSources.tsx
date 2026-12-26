import { ReferenceCoverage } from "../figures/ReferenceCoverage";
import { EvidenceBadge, EvidenceBadges, EvidenceLegend, ModuleMark } from "../PublicParts";
import type { PublicCopy } from "../copy/types";
import { PUBLIC_MODULE_IDS } from "../publicNav";
import { Row } from "./Row";

/** What the checks compare with, then one closed row per capability: limits, sources, a worked example. */
export function HelpSources({ c }: { c: PublicCopy }) {
  const t = c.moduleSections;
  return (
    <div id="sources">
      <ReferenceCoverage />
      <h3 className="pub-h3 pub-subhead">{c.help.checksHeading}</h3>
      <div className="hlp-rows">
        {PUBLIC_MODULE_IDS.map((id) => {
          const m = c.modules[id];
          return (
            <Row
              key={id}
              id={`limits-${id}`}
              module={id}
              mark={<ModuleMark id={id} />}
              title={m.role}
              note={
                <>
                  {m.name} · <span lang="hi">{m.native}</span> · {m.meaning} · {c.common.checksAgainst}: {m.against}
                </>
              }
            >
              <div className="hlp-split">
                <section>
                  <h4>{t.limitations}</h4>
                  <ul className="pub-list pub-list-limits">
                    {m.limitations.map((x) => (
                      <li key={x}>{x}</li>
                    ))}
                  </ul>
                </section>
                <section>
                  <h4>{t.does}</h4>
                  <ul className="pub-list">
                    {m.does.map((x) => (
                      <li key={x}>{x}</li>
                    ))}
                  </ul>
                </section>
              </div>

              <h4>{t.references}</h4>
              <ul className="hlp-notes">
                {m.references.map((r) => (
                  <li key={r.name}>
                    <h5>{r.name}</h5>
                    <p>{r.detail}</p>
                    <p>
                      {t.referenceDate}: {r.date}
                    </p>
                    <p className="hlp-source">
                      {t.referenceLocation}: {r.location}
                    </p>
                  </li>
                ))}
              </ul>

              <h4>
                {t.example}: {m.example.title}
              </h4>
              <figure className="pub-example">
                <div className="pub-example-head">
                  <span className="pub-synthetic">{c.common.synthetic}</span>
                  <p>{m.example.intro}</p>
                </div>
                <ul className="pub-example-rows">
                  {m.example.rows.map((r) => (
                    <li key={r.label}>
                      <span className="pub-example-label">{r.label}</span>
                      <span className="pub-example-value">
                        {r.value}
                        {r.note && <small>{r.note}</small>}
                      </span>
                      <span>{r.evidence && <EvidenceBadge state={r.evidence} size="sm" />}</span>
                    </li>
                  ))}
                </ul>
                <p className="pub-example-conclusion">{m.example.conclusion}</p>
                <figcaption className="pub-example-foot">{c.common.syntheticNote}</figcaption>
              </figure>

              <h4>{t.evidence}</h4>
              <EvidenceBadges states={m.evidence} />
            </Row>
          );
        })}

        <Row id="labels" title={c.evidence.heading} note={c.evidence.lede}>
          <EvidenceLegend />
          <h4>{c.evidence.provenanceHeading}</h4>
          <ul className="hlp-notes">
            {c.evidence.provenance.map((p) => (
              <li key={p.title}>
                <h5>{p.title}</h5>
                <p>{p.body}</p>
              </li>
            ))}
          </ul>
        </Row>
        <HelpLanguages c={c} />
      </div>
    </div>
  );
}

function HelpLanguages({ c }: { c: PublicCopy }) {
  const h = c.help;
  return (
    <Row id="languages" title={h.languages.heading} note="English, हिंदी, मराठी">
      <ul className="hlp-notes">
        {h.languages.items.map((l) => (
          <li key={l.title}>
            <h4>{l.title}</h4>
            <p>{l.body}</p>
          </li>
        ))}
      </ul>
    </Row>
  );
}
