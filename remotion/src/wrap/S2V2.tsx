import React from "react";
import { Audio, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COUL, DISPLAY, LABEL, MARGE_G } from "./tokens";
import { courbes, prog, progC, LENT } from "./anim";
const SLOW = LENT[2];
import { Sources } from "./Sources";
import { Grandit } from "./Grandit";
import { I_PIC_MOIS, LETTRES_MOIS, MOIS, NOM_MOIS_PIC, SOURCES_TEXTE, TEXTES, TOTAL } from "./data";
import { Polices } from "./Polices";
import { BASE, LONGUEUR, RAILS, fractionDe, positionWagon, px, py } from "./Rails";
import { Wagon } from "./Wagon";
import { Calendrier } from "./Calendrier";
import { DECALAGE_MUSIQUE_S } from "./S1V2";

const BATT = 60 / 127;
const DUREE_PRECEDENTE_S = 3; // longueur de la scène 1
const RESTE = DUREE_PRECEDENTE_S - DECALAGE_MUSIQUE_S;
const BEAT0 = Math.ceil(RESTE / BATT) * BATT - RESTE;
export const temps = (k: number): number => BEAT0 + k * BATT; // temps forts locaux à la scène 2
const F_SEPT = fractionDe(I_PIC_MOIS);
// Chronologie en secondes de scène : calendrier d'abord, puis les pages rejoignent la courbe, puis le wagon monte.
const T_CAL = 0.5; // apparition des pages
const T_DIM = 2.0; // le mois record se détache
const T_RETOUR = 2.8; // les pages partent vers la courbe
const T_TRACE = 3.7; // la courbe se dessine
const T_DEPART = 3.9;
const T_SOMMET_S = 6.4; // le wagon arrive au sommet
const T_SWAP = 6.5; // le titre devient le nom du mois record
const T_GROS = 7.3; // la page du mois record grandit

/** Fraction de rail parcourue : la vitesse monte progressivement jusqu'au sommet (courbe puissance 1,8). */
export function fractionWagon(t: number): number {
  const u = Math.max(0, Math.min(1, (t - T_DEPART) / (T_SOMMET_S - T_DEPART)));
  return 0.015 + (F_SEPT - 0.015) * Math.pow(u, 1.7);
}

const Valeurs: React.FC<{ t: number; f: number }> = ({ t, f }) => (
  <>
    {MOIS.map((v, i) => {
      const p = Math.max(0, Math.min(1, (f - fractionDe(i) + 0.02) / 0.05)); // la valeur se pose quand le wagon passe
      return (
        <React.Fragment key={i}>
          <div style={{ position: "absolute", left: px(i) - 44, top: BASE + 18, width: 88, textAlign: "center", font: `800 34px/1 ${LABEL}`, opacity: prog(t, T_TRACE + i * 0.1, 0.5) }}>{LETTRES_MOIS[i]}</div>
          <div style={{ position: "absolute", left: px(i) - 60, top: py(i) - 170, width: 120, textAlign: "center", font: `900 40px/1 ${DISPLAY}`, opacity: p, transform: `translateY(${(1 - p) * 24}px) scale(${0.8 + 0.2 * p})` }}>{Math.round(v * p)}</div>
        </React.Fragment>
      );
    })}
  </>
);

const Titres: React.FC<{ t: number }> = ({ t }) => {
  const sortie = 1 - progC(t, T_SWAP - 0.1, 0.2, courbes.deplacement);
  const tampon = progC(t, T_SWAP, 0.4, courbes.deplacement);
  const sous = progC(t, T_SWAP + 0.3, 0.5, courbes.sortie);
  return (
    <>
      <div style={{ position: "absolute", left: MARGE_G, top: 100, width: 936, font: `900 66px/1.05 ${DISPLAY}`, textTransform: "uppercase", opacity: sortie * prog(t, 0, 0.7) }}>{TEXTES.mois_titre}</div>
      <div style={{ position: "absolute", left: MARGE_G, top: 350, font: `700 36px/1.2 ${LABEL}`, opacity: sortie * prog(t, 0.4, 0.7) }}>{TOTAL} candidatures</div>
      <Sources left={MARGE_G} top={420} texte={SOURCES_TEXTE} opacity={sortie * prog(t, 0.6, 0.7)} />
      <div style={{ position: "absolute", left: MARGE_G, top: 100, font: `900 100px/1 ${DISPLAY}`, textTransform: "uppercase", opacity: Math.min(1, tampon * 4), transform: `scale(${1.06 - 0.06 * tampon})`, transformOrigin: "0 50%" }}>{NOM_MOIS_PIC}</div>
      <div style={{ position: "absolute", left: MARGE_G, top: 250, width: 900, font: `700 38px/1.2 ${LABEL}`, opacity: sous, transform: `translateY(${(1 - sous) * 30}px)` }}>{TEXTES.mois_sous_titre}</div>
    </>
  );
};

/** Scène 2 : le calendrier des mois d'abord, puis les pages rejoignent la courbe et le wagon monte au mois record. Fond rose. */
export const S2V2: React.FC<{ musique: boolean }> = ({ musique }) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps / SLOW;
  const f = fractionWagon(t);
  const pos = positionWagon(f);
  const trace = progC(t, T_TRACE, 2.0, courbes.sortie);
  const courbe = progC(t, T_TRACE - 0.1, 0.2, courbes.sortie);
  const T_G = T_GROS; // la page du mois record (cobalt) grandit depuis le sommet : fond de la scène 3
  const sommet = { x: px(I_PIC_MOIS), y: py(I_PIC_MOIS) - 40 };
  const SEPT = { x: sommet.x - 36, y: sommet.y - 64, w: 72, h: 128 }; // page réduite à 35 % posée sur le point
  return (
    <div style={{ position: "absolute", inset: 0, background: COUL.rose, color: COUL.encre, overflow: "hidden" }}>
      <Polices />
      <div style={{ position: "absolute", inset: 0, }}>
        <Titres t={t} />
        <Calendrier t={t} apparition={T_CAL} retour={T_RETOUR} dimDebut={T_DIM} />
        <div style={{ position: "absolute", inset: 0, opacity: courbe }}>
          <svg style={{ position: "absolute", left: 0, top: 0 }} width={1080} height={1920}>
            <g opacity={0.5}>
              {MOIS.map((_, i) => <line key={i} x1={px(i)} y1={py(i)} x2={px(i)} y2={BASE} stroke={COUL.encre} strokeWidth={6} strokeDasharray={1} pathLength={1} strokeDashoffset={1 - prog(t, T_TRACE + 0.3 + i * 0.12, 0.6)} />)}
            </g>
            <path d={RAILS} fill="none" stroke={COUL.encre} strokeWidth={22} strokeLinecap="round" strokeDasharray={LONGUEUR} strokeDashoffset={LONGUEUR * (1 - trace)} />
            <path d={RAILS} fill="none" stroke={COUL.blanc} strokeWidth={8} strokeLinecap="round" strokeDasharray={LONGUEUR} strokeDashoffset={LONGUEUR * (1 - trace)} />
            <g><Wagon x={pos.x} y={pos.y} angle={pos.angle} couleur={COUL.jaune} /></g>
          </svg>
          <Valeurs t={t} f={f} />
        </div>
      </div>
      <Grandit t={t} debut={T_G} de={SEPT} couleur={COUL.cobalt} />
      {musique ? <Audio src={staticFile("wrap/Brain-Dance.mp3")} startFrom={Math.round((DECALAGE_MUSIQUE_S + DUREE_PRECEDENTE_S) * fps)} volume={(fr) => interpolate(fr / fps, [8.0 * SLOW, 8.4 * SLOW], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.linear })} /> : null}
    </div>
  );
};
