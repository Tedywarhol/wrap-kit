import React from "react";
import { Audio, staticFile, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { COUL, DISPLAY, LABEL, MARGE_G } from "./tokens";
import { courbes, progC, LENT } from "./anim";
const SLOW = LENT[1];
import { Sources } from "./Sources";
import { Grandit } from "./Grandit";
import { pop } from "./anim";
import { SOURCES_TEXTE, TEXTES, TOTAL } from "./data";
import { Polices } from "./Polices";
import { Trait } from "./Trait";
import { FondEnveloppes } from "./FondEnveloppes";
import { Odometre } from "./Odometre";

const BATT = 60 / 127;
export const DECALAGE_MUSIQUE_S = 0.37; // premier temps estimé de Brain Dance (à affiner)

/** Scène 1 (0 à 3 s), version animée : fond d'enveloppes en pop, compteur qui roule, tampon, phrase, poussée vers l'écran 2. */
export const S1V2: React.FC<{ musique: boolean }> = ({ musique }) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps / SLOW;
  const tampon = progC(t, 3 * BATT, 0.25, courbes.deplacement);
  const phrase = progC(t, 4 * BATT, 0.3, courbes.sortie);
  const T_G = 6 * BATT; // l'enveloppe rose grandit : fond de la scène 2
  const ENV = { x: 640, y: 1340, w: 300, h: 200 };
  const pose = progC(t, 2 * BATT, 0.3, courbes.sortie);
  return (
    <div style={{ position: "absolute", inset: 0, background: COUL.jaune, overflow: "hidden" }}>
      <Polices />
      <div style={{ position: "absolute", inset: 0, background: COUL.jaune }}>
        <FondEnveloppes t={t} />
        <Trait t={t} debut={0.1} couleur={COUL.encre} style={{ left: MARGE_G, top: 360 }} />
        <div style={{ transform: `scale(${1 + 0.03 * (1 - pose)})`, transformOrigin: "30% 50%" }}>
          <Odometre valeur={String(TOTAL)} t={t} left={MARGE_G - 8} top={470} />
        </div>
        <div style={{ position: "absolute", left: MARGE_G, top: 930, font: `900 84px/1 ${DISPLAY}`, WebkitTextStroke: `18px ${COUL.jaune}`, paintOrder: "stroke fill", textTransform: "uppercase", opacity: interpolate(tampon, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }), transform: `scale(${1.06 - 0.06 * tampon})`, transformOrigin: "0 50%" }}>candidatures</div>
        <div style={{ position: "absolute", left: MARGE_G, top: 1090, font: `800 54px/1.15 ${LABEL}`, WebkitTextStroke: `14px ${COUL.jaune}`, paintOrder: "stroke fill", opacity: phrase, transform: `translateY(${(1 - phrase) * 30}px)` }}>{TEXTES.accroche}</div>
        <Sources left={MARGE_G} top={1230} texte={SOURCES_TEXTE} opacity={phrase} />
        <div style={{ position: "absolute", left: ENV.x, top: ENV.y, width: ENV.w, height: ENV.h, background: COUL.rose, border: `8px solid ${COUL.encre}`, borderRadius: 26, boxShadow: `12px 12px 0 ${COUL.encre}`, boxSizing: "border-box", transform: `scale(${pop(t - 3 * BATT)})` }}><svg width="100%" height="100%" viewBox="0 0 300 200" preserveAspectRatio="none"><path d="M10 14 L150 118 L290 14" fill="none" stroke={COUL.encre} strokeWidth={8} strokeLinejoin="round" /></svg></div>
      </div>

      <Grandit t={t} debut={T_G} de={ENV} couleur={COUL.rose} enveloppe />
      {musique ? <Audio src={staticFile("wrap/Brain-Dance.mp3")} startFrom={Math.round(DECALAGE_MUSIQUE_S * fps)} volume={(f) => interpolate(f / fps, [3.2 * SLOW, 3.6 * SLOW], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} /> : null}
    </div>
  );
};
