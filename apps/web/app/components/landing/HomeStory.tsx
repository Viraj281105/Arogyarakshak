import { requestLanguage } from "../../i18n/server";
import { localisedPublicCopy } from "../public/publicCopy";
import { Section } from "../public/PublicParts";
import { PictureTabs } from "./PictureTabs";
import { SyntheticPill } from "./parts";
import { ActScene } from "./scenes/ActScene";
import { CheckScene } from "./scenes/CheckScene";
import { ReadScene } from "./scenes/ReadScene";
import { UploadScene } from "./scenes/UploadScene";

/** "Follow one letter" (Server Component): four pictures, each saying what is kept at that moment. */
export async function HomeStory() {
  const c = await localisedPublicCopy(await requestLanguage());
  const s = c.landing.story;
  const letter = { title: c.landing.hero.letterTitle, reason: c.landing.hero.letterReason };
  const pictures = {
    upload: <UploadScene copy={s.upload} letter={letter} />,
    read: <ReadScene copy={s.read} letter={letter} />,
    check: <CheckScene copy={s.check} />,
    act: <ActScene copy={s.act} />,
  };
  return (
    <div id="story">
      <Section id="lp-story" kicker={s.kicker} heading={s.heading} lede={<>{s.lede} <SyntheticPill>{c.common.synthetic}</SyntheticPill></>}>
        <PictureTabs
          prefix="scene"
          className="hp-story"
          label={s.tablistLabel}
          next={s.next}
          ids={s.scenes.map((x) => x.id)}
          labels={s.scenes.map((x, i) => (
            <span key={x.id} className="hp-step">
              <b aria-hidden="true">{i + 1}</b>
              {x.verb}
            </span>
          ))}
          panels={s.scenes.map((x) => (
            <figure key={x.id} className="hp-picture">
              {pictures[x.id]}
              <figcaption>
                <h3>{x.title}</h3>
                <p className="hp-kept">
                  <strong>{s.keptLabel}</strong>
                  {x.kept}
                </p>
              </figcaption>
            </figure>
          ))}
        />
      </Section>
    </div>
  );
}
