import React from "react";
import { Audio, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COUL, DISPLAY, LABEL, MARGE_G } from "./tokens";
import { courbes, prog, progC, LENT } from "./anim";
const SLOW = LENT[5];
import { I_PIC_JOUR, JOURS_SEMAINE as JOURS, MAX_JOUR, SOURCES_TEXTE, TOTAL } from "./data";
import { Polices } from "./Polices";
import { Sources } from "./Sources";
import { Grandit } from "./Grandit";
import { DECALAGE_MUSIQUE_S } from "./S1V2";

const DEBUT_GLOBAL_S = 45.4; // scènes 1 à 4 (durées réelles cumulées), calage musique non vérifié
const FOND = COUL.vert;
const COULEURS = [COUL.rose, COUL.encre, COUL.jaune, COUL.corail, COUL.blanc, COUL.cobalt, COUL.blanc] as const;
const TEXTE = [COUL.encre, COUL.blanc, COUL.encre, COUL.encre, COUL.encre, COUL.blanc, COUL.encre] as const;
// Chronologie en secondes de scène (temps réel = × SLOW) : la roulette d'abord, puis les barres
const T_ROUL = 0.9;
const T_CONST = 1.4;
const T_FREIN = 1.6;
const T_GROS = T_ROUL + T_CONST + T_FREIN;
const T_SORTIE_ROUL = T_GROS + 1.2;
const T_BARRES = T_SORTIE_ROUL + 0.3;
const PAS_BARRE = 0.35;
const T_GRANDIT = T_BARRES + 6 * PAS_BARRE + 1.3; // la barre du jour record grandit
const PAS = 220;
const YC = 1000; // centre de la fenêtre de la roulette
const CIBLE = 21 + I_PIC_JOUR; // la carte du jour record (jour % 7 = I_PIC_JOUR) arrive au centre
const V = CIBLE / (T_CONST + T_FREIN / 2); // cartes par seconde en croisière

/** Indice (flottant) de la carte au centre : vitesse constante puis freinage linéaire. */
function defilement(t: number): number {
  const u = t - T_ROUL;
  if (u <= 0) return 0;
  if (u < T_CONST) return V * u;
  const tau = Math.min(u - T_CONST, T_FREIN);
  return V * T_CONST + V * (tau - (tau * tau) / (2 * T_FREIN));
}

const Barres: React.FC<{ t: number }> = ({ t }) => {
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <svg width={0} height={0}>
        <defs>
          <pattern id="env5" width={70} height={52} patternUnits="userSpaceOnUse">
            <rect x={4} y={6} width={56} height={38} rx={4} fill={COUL.blanc} stroke={COUL.encre} strokeWidth={4} />
            <path d="M6 8 L32 28 L58 8" fill="none" stroke={COUL.encre} strokeWidth={4} />
          </pattern>
        </defs>
      </svg>
      {JOURS.map((j, i) => {
        const d = T_BARRES + i * PAS_BARRE;
        const p = progC(t, d, 1.0, courbes.sortie);
        if (p <= 0) return null;
        const y = 400 + i * 160;
        const largeur = Math.max(70, (j.n / MAX_JOUR) * 600) * p;
        const mardi = i === I_PIC_JOUR;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: MARGE_G, top: y, width: 150, height: 112, display: "flex", alignItems: "center", font: `900 34px/1 ${LABEL}`, opacity: Math.min(1, p * 3) }}>{j.nom}</div>
            <div style={{ position: "absolute", left: 230, top: y, width: largeur, height: 112, background: mardi ? COUL.encre : COULEURS[i], border: `8px solid ${COUL.encre}`, borderRadius: 18, boxShadow: `10px 10px 0 ${COUL.encre}`, overflow: "hidden", boxSizing: "border-box" }}>
              <svg width="100%" height="100%"><rect width="100%" height="100%" fill="url(#env5)" /></svg>
            </div>
            <div style={{ position: "absolute", left: 230 + largeur + 22, top: y + (mardi ? 12 : 26), font: `900 ${mardi ? 70 : 56}px/1 ${DISPLAY}`, opacity: Math.min(1, p * 3) }}>{Math.round(j.n * p)}</div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

const Roulette: React.FC<{ t: number }> = ({ t }) => {
  const sortie = progC(t, T_SORTIE_ROUL, 0.5, courbes.deplacement);
  const entree = progC(t, T_ROUL - 0.3, 0.4, courbes.sortie) * (1 - sortie);
  if (entree <= 0) return null;
  const s = defilement(t);
  const gros = progC(t, T_GROS, 0.7, courbes.deplacement);
  return (
    <div style={{ position: "absolute", left: 0, top: 340, width: 1080, height: 1240, overflow: "hidden", opacity: entree, transform: `translateX(${-420 * sortie}px)` }}>
      {Array.from({ length: CIBLE + 7 }, (_, j) => {
        const d = j - s; // distance au centre en cartes
        const y = YC - 340 + d * PAS + (d === 0 ? 0 : Math.sign(d) * 140 * gros) - 85;
        if (y < -200 || y > 1300) return null;
        const jour = j % 7;
        const centre = j === CIBLE;
        const h = centre ? 170 + 250 * gros : 170;
        const top = centre ? y - 125 * gros : y;
        const x = centre ? 72 - 32 * gros : 72;
        const w = centre ? 936 + 64 * gros : 936;
        return (
          <div key={j} style={{ position: "absolute", left: x, top, width: w, height: h, background: centre ? COUL.encre : COULEURS[jour], color: centre ? COUL.blanc : TEXTE[jour], border: `8px solid ${COUL.encre}`, borderRadius: 26, boxShadow: `12px 12px 0 ${centre && gros > 0.5 ? COUL.rose : COUL.encre}`, boxSizing: "border-box", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", font: `900 ${centre ? 70 + 80 * gros : 70}px/1 ${DISPLAY}` }}>
            <span>{JOURS[jour].long}</span>
            {centre ? <span style={{ font: `900 ${130 * gros}px/1 ${DISPLAY}`, color: COUL.jaune, marginTop: 10 * gros, height: 130 * gros, overflow: "hidden", opacity: gros }}>{MAX_JOUR}</span> : null}
          </div>
        );
      })}
    </div>
  );
};

/** Scène 5 : sept jours, barres d'enveloppes puis roulette qui s'arrête sur le jour record. Fond menthe ; la carte noire grandit vers la scène 6. */
export const S5V2: React.FC<{ musique: boolean }> = ({ musique }) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps / SLOW;
  const titre = prog(t, 0.1, 0.8);
  const largeurPic = Math.max(70, (JOURS[I_PIC_JOUR].n / MAX_JOUR) * 600);
  const carte = { x: 230, y: 400 + I_PIC_JOUR * 160, w: largeurPic, h: 112 }; // la barre du jour record
  return (
    <div style={{ position: "absolute", inset: 0, background: FOND, color: COUL.encre, overflow: "hidden" }}>
      <Polices />
      <div style={{ position: "absolute", left: MARGE_G, top: 100, width: 936, font: `900 64px/1.05 ${DISPLAY}`, textTransform: "uppercase", opacity: titre, transform: `translateY(${(1 - titre) * 30}px)` }}>Sept jours,<br />{TOTAL} candidatures</div>
      <Barres t={t} />
      <Roulette t={t} />
      <Sources left={MARGE_G} top={1700} texte={SOURCES_TEXTE} opacity={prog(t, 0.8, 0.7)} />
      <Grandit t={t} debut={T_GRANDIT} de={carte} couleur={COUL.encre} rayon={18} />
      {musique ? <Audio src={staticFile("wrap/Brain-Dance.mp3")} startFrom={Math.round((DECALAGE_MUSIQUE_S + DEBUT_GLOBAL_S) * fps)} volume={(fr) => interpolate(fr / fps, [(T_GRANDIT + 0.2) * SLOW, (T_GRANDIT + 0.7) * SLOW], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.linear })} /> : null}
    </div>
  );
};
