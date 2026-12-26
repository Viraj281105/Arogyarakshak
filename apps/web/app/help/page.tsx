import type { Metadata } from "next";
import "../components/public/help/help.css";
import { HelpAbout } from "../components/public/help/HelpAbout";
import { HelpAsk } from "../components/public/help/HelpAsk";
import { HelpPrivacy } from "../components/public/help/HelpPrivacy";
import { HelpSources } from "../components/public/help/HelpSources";
import { OpenLinkedRow } from "../components/public/help/OpenLinkedRow";
import { PublicPage } from "../components/public/PublicParts";
import { localisedPublicCopy, pageTitle } from "../components/public/publicCopy";
import { requestLanguage } from "../i18n/server";

export async function generateMetadata(): Promise<Metadata> {
  const { meta } = (await localisedPublicCopy(await requestLanguage())).help;
  return { title: pageTitle(meta.title), description: meta.description };
}

/**
 * /help (Server Component): the one support page. Questions, your data, limits and sources, about.
 * It replaced the platform, how-it-works, security and about pages (ADR-052).
 */
export default async function HelpPage() {
  const c = await localisedPublicCopy(await requestLanguage());
  return (
    <PublicPage module="kadi">
      <header className="hlp-hero">
        <p className="pub-kicker">{c.help.kicker}</p>
        <h1 className="pub-title">{c.help.headline}</h1>
        <nav aria-label={c.help.jumpLabel}>
          <ul className="hlp-jump">
            {c.help.jump.map((j) => (
              <li key={j.id}>
                <a href={`#${j.id}`}>{j.label}</a>
              </li>
            ))}
          </ul>
        </nav>
      </header>
      <HelpAsk c={c} />
      <HelpPrivacy c={c} />
      <HelpSources c={c} />
      <HelpAbout c={c} />
      <OpenLinkedRow />
    </PublicPage>
  );
}
