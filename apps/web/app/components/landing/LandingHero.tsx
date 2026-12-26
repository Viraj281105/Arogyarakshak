import { requestLanguage } from "../../i18n/server";
import { TransitionLink } from "../../shell/TransitionLink";
import { MolecularNetworkBackground } from "../illustrations/Backgrounds";
import { localisedPublicCopy } from "../public/publicCopy";
import { ArrowIcon } from "../public/PublicParts";
import { Mark, Paper, SyntheticPill } from "./parts";

/** The opening (Server Component): one promise, one button, and a rejection becoming an appeal. */
export async function LandingHero() {
  const copy = await localisedPublicCopy(await requestLanguage());
  const c = copy.landing;
  return (
    <section className="lp-hero lp-hero-has-bg" aria-labelledby="lp-hero-title">
      <MolecularNetworkBackground intensity={0.45} />
      <div className="lp-hero-copy">
        <p className="lp-eyebrow">
          <span className="lp-eyebrow-dot" aria-hidden="true" />
          {c.eyebrow}
        </p>
        <h1 id="lp-hero-title" className="lp-display">
          {c.headlineLead} <em>{c.headlineEmphasis}</em>
        </h1>
        <p className="lp-lede">{c.lede}</p>
        <div className="lp-cta-row">
          <TransitionLink href={c.primaryCta.href} className="btn btn-primary btn-lg">
            {c.primaryCta.label}
            <ArrowIcon size={18} />
          </TransitionLink>
          <a href={c.secondaryCta.href} className="btn btn-ghost btn-lg">
            {c.secondaryCta.label}
          </a>
        </div>
        <ul className="hp-assurances">
          {c.assurances.map((a) => (
            <li key={a}>
              <Mark name="yes" />
              {a}
            </li>
          ))}
        </ul>
      </div>
      <figure className="hp-turn">
        <Paper heading={c.hero.letterTitle} marked={c.hero.letterReason} tone="rejected" lines={7} />
        <svg className="hp-turn-arrow" viewBox="0 0 120 80" aria-hidden="true" focusable="false">
          <path d="M8 62C30 14 78 10 108 40M108 40l-4-22M108 40L86 38" />
        </svg>
        <Paper heading={c.hero.appealTitle} marked={c.hero.appealBasis} tone="draft" lines={7} />
        <figcaption>
          <span className="hp-reminder">
            <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
              <path d="M5 5h14v15H5zM5 10h14M9 3v4M15 3v4" />
            </svg>
            {c.hero.reminder}
          </span>
          <SyntheticPill>{copy.common.synthetic}</SyntheticPill>
        </figcaption>
      </figure>
    </section>
  );
}
