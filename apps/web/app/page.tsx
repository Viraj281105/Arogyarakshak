import type { Metadata } from "next";
import "./components/landing/pictures.css";
import "./components/landing/home.css";
import { HomePapers } from "./components/landing/HomePapers";
import { HomeQuestions } from "./components/landing/HomeQuestions";
import { HomeStory } from "./components/landing/HomeStory";
import { LandingHero } from "./components/landing/LandingHero";
import { LandingPage } from "./components/landing/LandingPage";
import { localisedPublicCopy } from "./components/public/publicCopy";
import { requestLanguage } from "./i18n/server";

export async function generateMetadata(): Promise<Metadata> {
  const { meta } = (await localisedPublicCopy(await requestLanguage())).landing;
  return { title: meta.title, description: meta.description };
}

/**
 * Public landing route (Server Component): a promise, one letter followed through four pictures,
 * five papers to choose from, and the last questions. Pictures first, little text: the limits are
 * tested in tests/home_page.test.ts. The case workspace lives at /app.
 */
export default function HomePage() {
  return (
    <LandingPage>
      <LandingHero />
      <HomeStory />
      <HomePapers />
      <HomeQuestions />
    </LandingPage>
  );
}
