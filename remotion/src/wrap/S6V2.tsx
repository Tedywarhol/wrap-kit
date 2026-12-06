import React from "react";
import { Audio, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COUL, DISPLAY, LABEL, MARGE_G } from "./tokens";
import { SOURCES_TEXTE, STATUTS as ST, TOTAL as TOTAL_REEL } from "./data";
import { courbes, prog, progC, LENT } from "./anim";
const SLOW = LENT[6];
import { Polices } from "./Polices";
import { Sources } from "./Sources";
import { Grandit } from "./Grandit";
import { DECALAGE_MUSIQUE_S } from "./S1V2";

const DEBUT_GLOBAL_S = 58.4; // scènes 1 à 5 (durées réelles cumulées), calage musique non vérifié
const GROUPE = Math.max(1, Math.ceil(TOTAL_REEL / 600)); // au-delà de 600 candidatures, un point en vaut plusieurs
const pts = (n: number): number => (n === 0 ? 0 : Math.max(1, Math.round(n / GROUPE)));
const STATUTS = [
  { nom: "sans réponse", n: ST.sansReponse, c: COUL.blanc },
  { nom: "refus", n: ST.refus, c: COUL.rose },
  { nom: "en attente", n: ST.attente, c: COUL.jaune },
  { nom: "opportunités", n: ST.opportunites, c: COUL.vert },
  { nom: "signée", n: ST.signee, c: COUL.corail },
].map((x, i) => ({ ...x, p: i === 4 ? Math.max(1, pts(x.n)) : pts(x.n) })); // le point orange existe toujours : c'est lui qui grandit vers la scène 7
const TOTAL = STATUTS.reduce((acc, x) => acc + x.p, 0);
const COLS = Math.max(1, Math.min(21, Math.round(Math.sqrt(TOTAL * 0.793))));
const LIGNES = Math.ceil(TOTAL / COLS);
const PAS_GRILLE = Math.min(90, Math.floor(936 / COLS), Math.floor(1240 / LIGNES));
const X0 = COLS >= 18 ? 88 : Math.round((1080 - (COLS - 1) * PAS_GRILLE) / 2);
const PAR_LIGNE = Math.max(8, Math.ceil(Math.max(...STATUTS.map((x) => x.p)) / 55));
const PAS_PILE = Math.floor(168 / PAR_LIGNE);
const MOTS = ["zéro", "une", "deux", "trois", "quatre", "cinq"];
const ISSUES = MOTS[STATUTS.filter((x) => x.n > 0).length];
const COLS_X = [72, 262, 452, 642, 832];
const BAS_PILE = 1600;
const RECTS = [
  { x: 72, y: 380, w: 936, h: 600 },
  { x: 72, y: 1010, w: 540, h: 560 },
  { x: 640, y: 1010, w: 260, h: 560 },
  { x: 928, y: 1010, w: 80, h: 560 },
] as const;
const ORANGE = { x: 946, y: 1604, d: 44 };
// Chronologie en secondes de scène (temps réel = × SLOW)
const T_PLUIE = 0.1;
const T_A = 3.9;
const T_SURVOL = 5.8;
const T_C = 8.1;
const T_G = 11.1;

const h = (k: number, a: number): number => {
  const x = Math.sin(k * 12.9898 + a * 78.233) * 43758.5453;
  return x - Math.floor(x);
};
const lerp = (a: number, b: number, p: number): number => a + (b - a) * p;
const borne = (x: number): number => Math.max(0, Math.min(1, x));

type Pt = { s: number; i: number; k: number };
const POINTS: Pt[] = (() => {
  const out: Pt[] = [];
  let k = 0;
  STATUTS.forEach((st, s) => { for (let i = 0; i < st.p; i++) out.push({ s, i, k: k++ }); });
  return out;
})();

function pile(p: Pt): { x: number; y: number } {
  return { x: COLS_X[p.s] + 12 + (p.i % PAR_LIGNE) * PAS_PILE, y: BAS_PILE - Math.floor(p.i / PAR_LIGNE) * PAS_PILE };
}
function grille(p: Pt): { x: number; y: number } {
  return { x: X0 + (p.k % COLS) * PAS_GRILLE, y: 416 + Math.floor(p.k / COLS) * PAS_GRILLE };
}
function mosaique(p: Pt): { x: number; y: number } {
  if (p.s === 4) return { x: ORANGE.x + ORANGE.d / 2, y: ORANGE.y + ORANGE.d / 2 };
  const r = RECTS[p.s];
  return { x: r.x + r.w * (0.12 + 0.76 * h(p.k, 1)), y: r.y + r.h * (0.12 + 0.76 * h(p.k, 2)) };
}

const Point: React.FC<{ p: Pt; t: number }> = ({ p, t }) => {
  const dep = pile(p);
  const debut = T_PLUIE + Math.floor(p.i / PAR_LIGNE) * 0.055 + h(p.k, 3) * 0.15;
  const chute = borne((t - debut) / 0.7);
  if (chute <= 0 && t < T_A) return null;
  const dx = h(p.k, 4) * 200 - 100;
  let x = dep.x + dx * (1 - chute);
  let y = lerp(270 + h(p.k, 5) * 120, dep.y, chute * chute);
  const pa = progC(t, T_A + (p.k / TOTAL) * 0.5, 1.2, courbes.deplacement);
  const g = grille(p);
  x = lerp(x, g.x, pa); y = lerp(y, g.y, pa);
  const pc = progC(t, T_C + (h(p.k, 6)) * 0.5, 0.9, courbes.deplacement);
  const m = mosaique(p);
  x = lerp(x, m.x, pc); y = lerp(y, m.y, pc);
  const survol = pa >= 1 && pc <= 0 ? Math.sin(Math.PI * borne((t - (T_SURVOL + p.s * 0.4)) / 0.35)) : 0;
  const rayon = lerp(PAS_GRILLE * 0.21, PAS_GRILLE * 0.35, pa) * (1 + 0.4 * survol) * (p.s === 4 ? lerp(1, 1.4, pc) : 1);
  const opacite = p.s === 4 ? 1 : 1 - borne((pc - 0.55) / 0.45);
  if (opacite <= 0) return null;
  const dernier = p.s === 4;
  return <div style={{ position: "absolute", left: x - rayon, top: y - rayon, width: 2 * rayon, height: 2 * rayon, borderRadius: "50%", background: STATUTS[p.s].c, border: dernier ? `6px solid ${COUL.blanc}` : "none", boxSizing: "border-box", opacity: opacite }} />;
};

const Etiquettes: React.FC<{ t: number }> = ({ t }) => {
  const entree = progC(t, 3.2, 0.6, courbes.sortie);
  const sortie = progC(t, T_A, 0.4, courbes.deplacement);
  const o = entree * (1 - sortie);
  if (o <= 0) return null;
  return (
    <>
      {STATUTS.map((st, s) => {
        const haut = BAS_PILE - (Math.ceil(st.p / PAR_LIGNE) - 1) * PAS_PILE;
        return (
          <React.Fragment key={s}>
            <div style={{ position: "absolute", left: COLS_X[s], top: haut - 80, font: `900 52px/1 ${DISPLAY}`, color: st.c, opacity: o }}>{st.n}</div>
            <div style={{ position: "absolute", left: COLS_X[s], top: BAS_PILE + 30, width: 180, font: `800 20px/1.15 ${LABEL}`, color: COUL.blanc, opacity: o }}>{st.nom}</div>
          </React.Fragment>
        );
      })}
    </>
  );
};

const Legende: React.FC<{ t: number }> = ({ t }) => {
  const entree = progC(t, T_A + 1.6, 0.6, courbes.sortie);
  if (entree <= 0) return null;
  return (
    <div style={{ position: "absolute", left: MARGE_G, top: 1625, display: "flex", gap: 12, opacity: entree }}>
      {STATUTS.map((st, s) => {
        const pulse = 1 + 0.12 * Math.sin(Math.PI * borne((t - (T_SURVOL + s * 0.4)) / 0.35)) * (t < T_C ? 1 : 0);
        return (
          <div key={s} style={{ display: "flex", alignItems: "center", gap: 10, border: `5px solid ${st.c}`, borderRadius: 40, padding: "6px 18px 6px 10px", font: `900 36px/1 ${DISPLAY}`, color: COUL.blanc, transform: `scale(${pulse})` }}>
            <span style={{ width: 30, height: 30, borderRadius: "50%", background: st.c, display: "block" }} />{st.n}
          </div>
        );
      })}
    </div>
  );
};

const Mosaique: React.FC<{ t: number }> = ({ t }) => (
  <>
    {RECTS.map((r, s) => {
      const p = progC(t, T_C + 0.5 + s * 0.15, 0.7, courbes.sortie);
      if (p <= 0) return null;
      const st = STATUTS[s];
      const taille = [200, 120, 80, 30][s];
      return (
        <div key={s} style={{ position: "absolute", left: r.x, top: r.y, width: r.w, height: r.h, background: st.c, border: `8px solid ${COUL.encre}`, borderRadius: 22, boxShadow: "10px 10px 0 #444", boxSizing: "border-box", opacity: p, transform: `scale(${(0.9 + 0.1 * p) * (1 + 0.04 * Math.sin(Math.PI * borne((t - (T_C + 1.9 + s * 0.4)) / 0.4)))})`, overflow: "hidden", color: COUL.encre }}>
          <div style={{ position: "absolute", left: s === 3 ? 4 : 22, top: 14, font: `900 ${taille}px/1 ${DISPLAY}` }}>{Math.round(st.n * p)}</div>
          <div style={{ position: "absolute", left: s === 3 ? 28 : 26, bottom: 18, font: `800 ${s === 3 ? 24 : 30}px/1 ${LABEL}`, writingMode: s === 3 ? "vertical-rl" : "horizontal-tb", top: s === 3 ? 72 : undefined }}>{st.nom}</div>
        </div>
      );
    })}
  </>
);

/** Scène 6 : la pluie de points s'empile par statut, se range en grille du total, puis se regroupe en mosaïque ; le point orange « signée » grandit vers la scène 7. Fond noir. */
export const S6V2: React.FC<{ musique: boolean }> = ({ musique }) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps / SLOW;
  const titre = prog(t, 0.1, 0.8);
  return (
    <div style={{ position: "absolute", inset: 0, background: COUL.encre, color: COUL.blanc, overflow: "hidden" }}>
      <Polices />
      <div style={{ position: "absolute", left: MARGE_G, top: 100, width: 936, font: `900 64px/1.05 ${DISPLAY}`, textTransform: "uppercase", opacity: 1, transform: `translateY(${(1 - titre) * 30}px)` }}>{TOTAL_REEL} candidatures,<br />{ISSUES} issues</div>
      <Mosaique t={t} />
      {POINTS.map((p) => <Point key={p.k} p={p} t={t} />)}
      <Etiquettes t={t} />
      <Legende t={t} />
      {GROUPE > 1 ? <div style={{ position: "absolute", left: MARGE_G, top: 1560, font: `700 26px/1 ${LABEL}`, opacity: prog(t, T_A + 1.6, 0.6) }}>1 point = {GROUPE} candidatures</div> : null}
      <Sources left={MARGE_G} top={1700} texte={SOURCES_TEXTE} opacity={prog(t, 0.8, 0.7)} />
      <Grandit t={t} debut={T_G} duree={1.0} de={{ x: ORANGE.x, y: ORANGE.y, w: ORANGE.d, h: ORANGE.d }} couleur={COUL.corail} rayon={ORANGE.d / 2} bord={COUL.blanc} ombreMax={0} />
      {musique ? <Audio src={staticFile("wrap/Brain-Dance.mp3")} startFrom={Math.round((DECALAGE_MUSIQUE_S + DEBUT_GLOBAL_S) * fps)} volume={(fr) => interpolate(fr / fps, [(T_G + 0.3) * SLOW, (T_G + 1.0) * SLOW], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.linear })} /> : null}
    </div>
  );
};
