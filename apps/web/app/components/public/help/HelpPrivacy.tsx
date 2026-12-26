import { Section } from "../PublicParts";
import type { PublicCopy } from "../copy/types";
import { DataMap } from "../figures/DataMap";
import { Row } from "./Row";

/** The data map, how to delete, and every limitation in view; the full table and the controls in closed rows. */
export function HelpPrivacy({ c }: { c: PublicCopy }) {
  const h = c.help;
  const s = c.security;
  return (
    <div id="privacy">
      <Section id="help-privacy" heading={h.privacy.heading} lede={h.privacy.lede}>
        <DataMap copy={h.map} />

        <h3 id="delete" className="pub-h3 pub-subhead">{h.deletion.heading}</h3>
        <ul className="hlp-notes hlp-notes-3">
          {h.deletion.items.map((d) => (
            <li key={d.title}>
              <h4>{d.title}</h4>
              <p>{d.body}</p>
            </li>
          ))}
        </ul>

        <h3 id="limits" className="pub-h3 pub-subhead">{s.limitsHeading}</h3>
        <p className="hlp-sub">{s.limitsLede}</p>
        <ul className="hlp-notes hlp-limits">
          {s.limits.map((l) => (
            <li key={l.title}>
              <h4>{l.title}</h4>
              <p>{l.body}</p>
            </li>
          ))}
        </ul>

        <div className="hlp-rows">
          <Row id="data-table" title={s.flowHeading} note={s.flowLede}>
            <div className="pub-table-wrap" tabIndex={0} role="region" aria-label={s.flowHeading}>
              <table className="pub-table">
                <thead>
                  <tr>
                    {s.flowColumns.map((col) => (
                      <th key={col} scope="col">{col}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {s.flow.map((row) => (
                    <tr key={row.what}>
                      <th scope="row">{row.what}</th>
                      <td>{row.where}</td>
                      <td>{row.when}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Row>
          <Row id="controls" title={s.controlsHeading} note={s.lede}>
            <ul className="hlp-notes">
              {s.controls.map((ctl) => (
                <li key={ctl.title}>
                  <h4>{ctl.title}</h4>
                  <p>{ctl.body}</p>
                  <p className="hlp-source">
                    {c.common.sourcePrefix}: {ctl.source}
                  </p>
                </li>
              ))}
            </ul>
          </Row>
        </div>
      </Section>
    </div>
  );
}
