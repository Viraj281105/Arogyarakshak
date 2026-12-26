import type { PapersCopy } from "../../public/copy/types";
import { Mark } from "../parts";

// The published made-up receipt: ₹2.10 a tablet against a ₹2.05 ceiling, ₹2.15 with GST. The scale
// starts at zero, so the bar's length is the price.
const FULL = 2.5;
const at = (rupees: number) => `${((rupees / FULL) * 100).toFixed(1)}%`;

export function MedicinePaper({ copy }: { copy: PapersCopy["dawacheck"] }) {
  return (
    <div className="hp-price">
      <p className="hp-price-name">
        <strong>{copy.medicine}</strong>
        <span>{copy.working}</span>
      </p>
      <span className="hp-price-strip" aria-hidden="true">
        {Array.from({ length: 15 }, (_, i) => (
          <i key={i} />
        ))}
      </span>
      <span className="hp-price-bar" aria-hidden="true">
        <i style={{ "--to": at(2.1) } as React.CSSProperties} />
        <b style={{ "--at": at(2.05) } as React.CSSProperties} />
        <b className="hp-price-gst" style={{ "--at": at(2.15) } as React.CSSProperties} />
      </span>
      <ul className="hp-price-key">
        <li><i className="hp-swatch" aria-hidden="true" />{copy.paid}</li>
        <li><i className="hp-swatch hp-swatch-ref" aria-hidden="true" />{copy.ceiling}</li>
        <li><i className="hp-swatch hp-swatch-gst" aria-hidden="true" />{copy.withGst}</li>
      </ul>
      <span className="hp-verdict">
        <Mark name="yes" />
        {copy.result}
      </span>
    </div>
  );
}
