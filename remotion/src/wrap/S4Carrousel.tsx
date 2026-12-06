import React from "react";
import { Audio, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COUL, DISPLAY, LABEL, MARGE_G } from "./tokens";
import { AVEC_ENTREPRISE, ENTREPRISES_N, SANS_ENTREPRISE, SOURCES_TEXTE, UNE_SEULE } from "./data";
import { courbes, prog, progC, LENT } from "./anim";
const SLOW = LENT[4];
import { Sources } from "./Sources";
import { Grandit } from "./Grandit";
import { Polices } from "./Polices";
import { Entreprise, useEntreprises } from "./useEntreprises";
import { DECALAGE_MUSIQUE_S } from "./S1V2";

const BATT = 60 / 127;
const DEBUT_GLOBAL_S = 24.5; // scènes 1 (3 s) + 2 (9 s) + 3 (12,5 s)
const RESTE = DEBUT_GLOBAL_S - DECALAGE_MUSIQUE_S;
const BEAT0 = Math.ceil(RESTE / BATT) * BATT - RESTE;
const temps = (k: number): number => BEAT0 + k * BATT;

const V = 1900; // vitesse de croisière (px/s)
const T_RAPIDE = 4.2;
const T_FREIN = 2.0;
const D = V * T_RAPIDE + (V * T_FREIN) / 2; // distance totale avant arrêt
const T_MORPH = temps(15);
const T_POUSSE = temps(23); // le classement reste lisible plus de 2 s
const PAL = [COUL.blanc, COUL.rose, COUL.vert, COUL.corail] as const;
const teinte = (nom: string): string => PAL[nom.length % 4];
const LARGEUR_PASTILLE = 440;
const HAUT_PASTILLE = 80;
const PAS = LARGEUR_PASTILLE + 26;
const X_FIN = 250;
const BANDES = 9;
const Y_BANDE = (r: number): number => 470 + r * 130;
const RANG_COUL = [COUL.rose, COUL.blanc, COUL.vert, COUL.corail, COUL.blanc] as const;
const Y_RANG = (i: number): number => 700 + i * 170;

/** Distance parcourue (0 à 1) : vitesse constante puis freinage linéaire (décélération constante). */
function parcours(t: number): number {
  if (t <= 0) return 0;
  if (t < T_RAPIDE) return (V * t) / D;
  const tau = Math.min(t - T_RAPIDE, T_FREIN);
  return (V * T_RAPIDE + V * (tau - (tau * tau) / (2 * T_FREIN))) / D;
}

const Pastille: React.FC<{ e: Entreprise }> = ({ e }) => (
  <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "space-between", background: e.n > 1 ? COUL.cobalt : teinte(e.nom), color: e.n > 1 ? COUL.blanc : COUL.encre, border: `4px solid ${COUL.encre}`, borderRadius: 60, padding: "0 10px 0 24px", boxSizing: "border-box", font: `800 28px/1 ${LABEL}` }}>
    <span style={{ display: "flex", alignItems: "center", gap: 14, overflow: "hidden", whiteSpace: "nowrap" }}>
      {e.logo ? <Img src={staticFile(`wrap/logos/${e.logo}.svg`)} style={{ height: 44, width: 44, flex: "none" }} /> : null}
      <span style={{ overflow: "hidden", textOverflow: "ellipsis" }}>{e.nom}</span>
    </span>
    <span style={{ flex: "none", width: 58, height: 58, borderRadius: "50%", background: COUL.encre, color: e.n > 1 ? COUL.jaune : COUL.blanc, display: "flex", alignItems: "center", justifyContent: "center", font: `900 28px/1 ${DISPLAY}` }}>{e.n}</span>
  </div>
);

const Rang: React.FC<{ e: Entreprise; i: number; t: number }> = ({ e, i, t }) => {
  const r = i + 2; // bande portant la pastille de rang i + 1 (bandes du milieu)
  const sens = r % 2 ? 1 : -1;
  const xBande = X_FIN + sens * D * (1 - parcours(t)) * -1;
  const m = progC(t, T_MORPH + i * 0.14, 1.0, courbes.deplacement);
  const x = xBande + (MARGE_G - xBande) * m;
  const respiration = 4 * Math.sin(2 * Math.PI * 0.6 * t + i) * m; // mouvement permanent une fois la liste en place
  const y = Y_BANDE(r) + (Y_RANG(i) - Y_BANDE(r)) * m + respiration;
  const w = LARGEUR_PASTILLE + (936 - LARGEUR_PASTILLE) * m;
  const h = HAUT_PASTILLE + (150 - HAUT_PASTILLE) * m;
  const entree = progC(t, 0, 0.01, courbes.sortie);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: entree, borderRadius: 60 * (1 - m) + 18 * m, background: RANG_COUL[i], border: `6px solid ${COUL.encre}`, boxShadow: `10px 10px 0 ${COUL.encre}`, color: COUL.encre, overflow: "hidden", boxSizing: "border-box" }}>
      <div style={{ position: "absolute", inset: 0, opacity: 1 - Math.min(1, m * 3), background: "transparent" }}>
        <Pastille e={e} />
      </div>
      <div style={{ position: "absolute", inset: 0, opacity: Math.max(0, m * 2 - 1), display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 34px", font: `800 38px/1 ${LABEL}`, background: RANG_COUL[i] }}>
        <span>{i + 1}. {e.nom}</span>
        <span style={{ font: `900 78px/1 ${DISPLAY}` }}>{e.n}</span>
      </div>
    </div>
  );
};

const Bande: React.FC<{ r: number; t: number; noms: Entreprise[]; logos: Entreprise[] }> = ({ r, t, noms, logos }) => {
  const sens = r % 2 ? 1 : -1;
  const decalage = sens * -1 * D * (1 - parcours(t));
  const fond = 1 - progC(t, T_MORPH, 0.6, courbes.sortie);
  const kCible = 0;
  return (
    <div style={{ position: "absolute", left: 0, top: Y_BANDE(r), width: 1080, height: HAUT_PASTILLE }}>
      {Array.from({ length: 27 }, (_, j) => {
        const k = sens === -1 ? j - 23 : j - 3; // la bande doit couvrir l'écran tout le long du trajet
        if (k === kCible && r >= 2 && r <= 6) return null; // remplacée par la pastille de rang
        const creneau = (((k + 3) % 6) + 6) % 6 === 0 ? r * 6 + Math.floor((k + 27) / 6) : -1; // un créneau sur six porte un logo, chaque logo une seule fois
        const e = creneau >= 0 && creneau < logos.length ? logos[creneau] : noms[(r * 97 + (k + 40) * 13) % noms.length];
        const x = X_FIN + k * PAS + decalage;
        if (x < -LARGEUR_PASTILLE || x > 1080) return null;
        return <div key={k} style={{ position: "absolute", left: x, top: 0, width: LARGEUR_PASTILLE, height: HAUT_PASTILLE, opacity: fond }}><Pastille e={e} /></div>;
      })}
    </div>
  );
};

/** Scène 4 : le carrousel d'entreprises qui défile très vite, puis ralentit et s'arrête sur le classement. Fond noir. */
export const S4Carrousel: React.FC<{ musique: boolean }> = ({ musique }) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps / SLOW;
  const liste = useEntreprises();
    const tete = liste ? liste.slice(0, 5) : [];
  const logos = liste ? liste.slice(5).filter((e) => e.logo) : [];
  const autres = liste ? liste.slice(5).filter((e) => !e.logo) : [];
  return (
    <div style={{ position: "absolute", inset: 0, background: COUL.jaune, color: COUL.encre, overflow: "hidden" }}>
      <Polices />
      {liste ? (
        <div style={{ position: "absolute", inset: 0, }}>
          <div style={{ position: "absolute", left: MARGE_G, top: 100, width: 936, font: `900 78px/1.02 ${DISPLAY}`, textTransform: "uppercase", opacity: prog(t, 0, 0.6) }}>
            Mes <span style={{ display: "inline-block", minWidth: 190, color: COUL.cobalt }}>{Math.round(ENTREPRISES_N * parcours(t))}</span> entreprises
          </div>
          <div style={{ position: "absolute", left: MARGE_G, top: 330, width: 936, font: `700 30px/1.3 ${LABEL}`, opacity: prog(t, 2.6, 0.6) }}>{AVEC_ENTREPRISE} candidatures{SANS_ENTREPRISE > 0 ? `, ${SANS_ENTREPRISE} sans entreprise` : ""}</div>
          {Array.from({ length: BANDES }, (_, r) => <Bande key={r} r={r} t={t} noms={autres} logos={logos} />)}
          {tete.map((e, i) => <Rang key={i} e={e} i={i} t={t} />)}
          <div style={{ position: "absolute", left: MARGE_G, top: 1600, width: 936, font: `700 28px/1.3 ${LABEL}`, opacity: progC(t, T_MORPH + 1.0, 0.6, courbes.sortie) }}>+ {UNE_SEULE} entreprises à une seule candidature</div>
          <Sources left={MARGE_G} top={1690} texte={SOURCES_TEXTE} opacity={progC(t, T_MORPH + 1.2, 0.6, courbes.sortie)} />
        </div>
      ) : null}
      <Grandit t={t} debut={T_POUSSE} de={{ x: MARGE_G, y: Y_RANG(2), w: 936, h: 150 }} couleur={COUL.vert} rayon={18} />
      {musique ? <Audio src={staticFile("wrap/Brain-Dance.mp3")} startFrom={Math.round((DECALAGE_MUSIQUE_S + DEBUT_GLOBAL_S) * fps)} volume={(fr) => interpolate(fr / fps, [11.6 * SLOW, 12.1 * SLOW], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.linear })} /> : null}
    </div>
  );
};
