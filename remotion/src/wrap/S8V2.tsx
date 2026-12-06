import React from "react";
import { Audio, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COUL, DISPLAY, LABEL, MARGE_G } from "./tokens";
import { ANNEE, PROFIL, STATUTS as ST, TEXTES, TOTAL } from "./data";
import { courbes, pop, prog, progC, LENT } from "./anim";
const SLOW = LENT[8];
import { Polices } from "./Polices";
import { Sources } from "./Sources";
import { DECALAGE_MUSIQUE_S } from "./S1V2";

const DEBUT_GLOBAL_S = 88.2; // scènes 1 à 7 (durées réelles cumulées), calage musique non vérifié
const FIN_S = 8.4;
const STATUTS = [
  { nom: "sans réponse", n: ST.sansReponse, c: COUL.blanc },
  { nom: "refus", n: ST.refus, c: COUL.rose },
  { nom: "en attente", n: ST.attente, c: COUL.jaune },
  ST.signee > 0 ? { nom: "signée", n: ST.signee, c: COUL.corail } : { nom: "opportunités", n: ST.opportunites, c: COUL.vert },
];
const BARRE = [
  { n: ST.sansReponse, c: COUL.blanc },
  { n: ST.refus, c: COUL.rose },
  { n: ST.attente, c: COUL.jaune },
  { n: ST.opportunites, c: COUL.vert },
  { n: ST.signee, c: COUL.corail },
];
// Chronologie en secondes de scène (temps réel = × SLOW)
const T_CARTE = 0.3;
const T_COMPTE = 1.1;
const T_TUILES = 2.4;
const T_BARRE = 3.4;
const T_PROFIL = 4.1;
const T_QUESTION = 4.8;
const T_CHIPS = 5.6;
const T_LIKE = 6.6;
const T_ABONNE = 7.2;

const Coeur: React.FC<{ plein: boolean }> = ({ plein }) => (
  <svg width={46} height={42} viewBox="0 0 24 22"><path d="M12 21 C-4 9 3 -1 12 6 C21 -1 28 9 12 21 Z" fill={plein ? COUL.rose : COUL.blanc} stroke={COUL.encre} strokeWidth={2.4} strokeLinejoin="round" /></svg>
);
const Signe: React.FC<{ coche: boolean }> = ({ coche }) => (
  <svg width={42} height={42} viewBox="0 0 24 24">{coche ? <path d="M3 13 L9 19 L21 5" fill="none" stroke={COUL.encre} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" /> : <path d="M12 3 V21 M3 12 H21" fill="none" stroke={COUL.encre} strokeWidth={4} strokeLinecap="round" />}</svg>
);

const Chip: React.FC<{ left: number; debut: number; t: number; fond: string; children: React.ReactNode; pulse: number }> = ({ left, debut, t, fond, children, pulse }) => {
  const s = pop(t - debut) * (1 + 0.22 * pulse);
  if (t < debut) return null;
  return <div style={{ position: "absolute", left, top: 1640, display: "flex", alignItems: "center", gap: 14, background: fond, border: `6px solid ${COUL.encre}`, borderRadius: 44, padding: "12px 30px", font: `900 36px/1 ${DISPLAY}`, boxShadow: `8px 8px 0 ${COUL.encre}`, transform: `scale(${s})`, transformOrigin: "50% 50%" }}>{children}</div>;
};

/** Scène 8 : carte de fin « Le Persévérant » à partager, question ouverte, like et abonnement. Fond jaune (même couleur que la scène 1 : la vidéo peut boucler). */
export const S8V2: React.FC<{ musique: boolean }> = ({ musique }) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps / SLOW;
  const carte = progC(t, T_CARTE, 0.8, courbes.sortie);
  const compte = progC(t, T_COMPTE, 1.2, courbes.sortie);
  const barre = progC(t, T_BARRE, 0.9, courbes.deplacement);
  const profil = prog(t, T_PROFIL, 0.6);
  const question = progC(t, T_QUESTION, 0.7, courbes.sortie);
  const bump = (d: number): number => Math.sin(Math.PI * Math.max(0, Math.min(1, (t - d) / 0.5)));
  const aime = t >= T_LIKE;
  const abonne = t >= T_ABONNE;
  return (
    <div style={{ position: "absolute", inset: 0, background: COUL.jaune, color: COUL.encre, overflow: "hidden" }}>
      <Polices />
      <div style={{ position: "absolute", left: 130, top: 150, width: 820, height: 1130, background: COUL.blanc, border: `8px solid ${COUL.encre}`, borderRadius: 26, boxShadow: `12px 12px 0 ${COUL.encre}`, boxSizing: "border-box", overflow: "hidden", opacity: Math.min(1, carte * 4), transform: `rotate(${lerpR(carte)}deg) scale(${0.6 + 0.4 * carte})` }}>
        <div style={{ background: COUL.encre, color: COUL.blanc, textAlign: "center", padding: "36px 20px", font: `900 66px/1.05 ${DISPLAY}` }}>{PROFIL.nom[0]}<br />{PROFIL.nom[1]}</div>
        <div style={{ position: "absolute", left: 0, width: "100%", top: 250, textAlign: "center", font: `900 280px/1 ${DISPLAY}`, color: COUL.cobalt, letterSpacing: -6 }}>{Math.round(TOTAL * compte)}</div>
        <div style={{ position: "absolute", left: 0, width: "100%", top: 560, textAlign: "center", font: `800 40px/1 ${LABEL}`, opacity: compte }}>candidatures en {ANNEE}</div>
        <div style={{ position: "absolute", left: 40, top: 650, display: "flex", gap: 14 }}>
          {STATUTS.map((s, i) => (
            <div key={i} style={{ width: 168, height: 210, background: s.c, border: `6px solid ${COUL.encre}`, borderRadius: 18, boxSizing: "border-box", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", transform: `scale(${t >= T_TUILES + i * 0.3 ? pop(t - T_TUILES - i * 0.3) : 0})` }}>
              <div style={{ font: `900 50px/1 ${DISPLAY}` }}>{s.n}</div>
              <div style={{ font: `800 ${s.nom.length > 10 ? 17 : 21}px/1.1 ${LABEL}`, marginTop: 8, textAlign: "center" }}>{s.nom}</div>
            </div>
          ))}
        </div>
        <div style={{ position: "absolute", left: 40, top: 920, width: 724, height: 60, display: "flex", border: `6px solid ${COUL.encre}`, borderRadius: 16, overflow: "hidden", boxSizing: "border-box" }}>
          {BARRE.map((b, i) => <div key={i} style={{ width: `${(b.n / TOTAL) * 100 * barre}%`, background: b.c, borderRight: i < 4 && barre > 0.99 ? `3px solid ${COUL.encre}` : "none" }} />)}
        </div>
        <div style={{ position: "absolute", left: 0, width: "100%", top: 1020, textAlign: "center", font: `800 28px/1.2 ${LABEL}`, opacity: profil }}>{PROFIL.regle}</div>
      </div>
      <div style={{ position: "absolute", left: MARGE_G, top: 1330, width: 936, height: 270, background: COUL.encre, color: COUL.blanc, borderRadius: 26, padding: "28px 34px", boxSizing: "border-box", boxShadow: `12px 12px 0 ${COUL.blanc}`, opacity: question, transform: `translateY(${(1 - question) * 80}px)`, display: "flex", alignItems: "center", gap: 30 }}>
        <div style={{ flex: 1 }}>
          <div style={{ font: `900 44px/1.1 ${DISPLAY}` }}>{TEXTES.fin}</div>
          <div style={{ font: `700 28px/1.25 ${LABEL}`, marginTop: 14 }}>Modifie-le, améliore-le : le code est ouvert.</div>
        </div>
        <div style={{ width: 214, height: 214, background: COUL.blanc, borderRadius: 14, padding: 10, boxSizing: "border-box", flexShrink: 0 }}><Img src={staticFile("wrap/qr.svg")} style={{ width: "100%", height: "100%", display: "block" }} /></div>
      </div>
      <Chip left={MARGE_G} debut={T_CHIPS} t={t} fond={aime ? COUL.rose : COUL.blanc} pulse={bump(T_LIKE)}><Coeur plein={aime} />Like</Chip>
      <Chip left={MARGE_G + 270} debut={T_CHIPS + 0.3} t={t} fond={abonne ? COUL.vert : COUL.blanc} pulse={bump(T_ABONNE)}><Signe coche={abonne} />{abonne ? "Abonné" : "Abonne-toi"}</Chip>
      <Sources left={MARGE_G} top={1745} texte={`n = ${TOTAL} · ${ANNEE}`} opacity={prog(t, 0.8, 0.7)} />
      {musique ? <Audio src={staticFile("wrap/Brain-Dance.mp3")} startFrom={Math.round((DECALAGE_MUSIQUE_S + DEBUT_GLOBAL_S) * fps)} volume={(fr) => interpolate(fr / fps, [(FIN_S - 0.8) * SLOW, FIN_S * SLOW], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.linear })} /> : null}
    </div>
  );
};

const lerpR = (p: number): number => -8 + 6 * p;
