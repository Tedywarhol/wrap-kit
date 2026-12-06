import React from "react";
import { Audio, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COUL, DISPLAY, LABEL, MARGE_G } from "./tokens";
import { ANNEE, SIGNATURE as FIN, TOTAL } from "./data";
import { courbes, prog, progC, LENT } from "./anim";
const SLOW = LENT[7];
import { Polices } from "./Polices";
import { Sources } from "./Sources";
import { Grandit } from "./Grandit";
import { DECALAGE_MUSIQUE_S } from "./S1V2";

const DEBUT_GLOBAL_S = 74.4; // scènes 1 à 6 (durées réelles cumulées), calage musique non vérifié
const FOND = COUL.corail;
// Chronologie en secondes de scène (temps réel = × SLOW)
const T_UN = 0.3;
const T_UN_SORTIE = 3.7;
const T_ENV = 4.2;
const T_FLAP = 5.1;
const T_LETTRE = 5.5;
const T_ENV_SORTIE = 6.6;
const T_SIGNE = 7.3;
const T_TAMPON = 8.5;
const T_G = 9.6;
const ENV = { x: 140, y: 1000, w: 800, h: 520 };
const PAPIER = { x: 140, y: 560, w: 800, h: 900 };
const TAMPON = { x: 650, y: 1250, d: 290 };
const SIGNATURE = "M10 150 C60 20 90 20 100 120 C110 190 160 40 200 100 C230 150 260 60 300 100 C340 140 380 90 540 120";

const h = (k: number, a: number): number => {
  const x = Math.sin(k * 12.9898 + a * 78.233) * 43758.5453;
  return x - Math.floor(x);
};
const lerp = (a: number, b: number, p: number): number => a + (b - a) * p;
const borne = (x: number): number => Math.max(0, Math.min(1, x));
const CONFETTIS = Array.from({ length: 90 }, (_, k) => ({ x: 30 + h(k, 1) * 1020, debut: 0.5 + h(k, 2) * 1.9, r: 11 + h(k, 3) * 9, c: [COUL.blanc, COUL.rose, COUL.jaune, COUL.vert][k % 4], dx: h(k, 4) * 120 - 60 }));

const Un: React.FC<{ t: number }> = ({ t }) => {
  const entree = progC(t, T_UN, 0.9, courbes.sortie);
  const sortie = progC(t, T_UN_SORTIE, 0.6, courbes.deplacement);
  if (entree <= 0 || sortie >= 1) return null;
  const echelle = lerp(0.7, 1, entree) * lerp(1, 0.3, sortie);
  return (
    <>
      {CONFETTIS.map((c, k) => {
        const u = borne((t - c.debut) / 1.8);
        if (u <= 0 || u >= 1) return null;
        return <div key={k} style={{ position: "absolute", left: c.x + c.dx * u, top: lerp(-40, 1960, u * u), width: 2 * c.r, height: 2 * c.r, borderRadius: "50%", background: c.c, opacity: 1 - sortie }} />;
      })}
      <div style={{ position: "absolute", left: 190, top: 330, width: 700, textAlign: "center", font: `900 ${FIN.gros.length > 2 ? 380 : FIN.gros.length > 1 ? 560 : 1000}px/1 ${DISPLAY}`, color: COUL.encre, textShadow: `18px 18px 0 ${COUL.blanc}`, opacity: Math.min(1, entree * 3) * (1 - sortie), transform: `scale(${echelle})`, transformOrigin: "50% 50%" }}>{FIN.gros}</div>
    </>
  );
};

const Contrat: React.FC<{ t: number }> = ({ t }) => {
  const entree = progC(t, T_ENV, 0.8, courbes.sortie);
  if (entree <= 0) return null;
  const decalEnv = (1 - entree) * 700;
  const sortieEnv = progC(t, T_ENV_SORTIE, 0.6, courbes.deplacement);
  const offEnv = decalEnv + sortieEnv * 1300;
  const flap = progC(t, T_FLAP, 0.6, courbes.deplacement);
  const monte = progC(t, T_LETTRE, 1.0, courbes.sortie);
  const trace = progC(t, T_SIGNE, 1.0, courbes.sortie);
  const secousse = t >= T_TAMPON && t < T_TAMPON + 0.5 ? 8 * Math.sin((t - T_TAMPON) * 40) * (1 - (t - T_TAMPON) / 0.5) : 0;
  const yPapier = lerp(ENV.y + 150, PAPIER.y, monte) + decalEnv;
  const echelleFlap = 1 - 2 * flap;
  const trait = { stroke: COUL.encre, strokeWidth: 8, strokeLinejoin: "round" as const };
  return (
    <>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: ENV.y + ENV.h + decalEnv, overflow: "hidden", zIndex: 2 }}>
        <div style={{ position: "absolute", left: PAPIER.x + secousse, top: yPapier, width: PAPIER.w, height: PAPIER.h, background: COUL.blanc, border: `8px solid ${COUL.encre}`, borderRadius: 14, boxShadow: `12px 12px 0 ${COUL.encre}`, boxSizing: "border-box", transform: `rotate(${-3 * monte}deg)` }}>
          <div style={{ position: "absolute", left: 60, top: 60, width: 480, height: 30, background: COUL.encre, borderRadius: 6 }} />
          {[130, 170, 210, 250, 290, 330].map((y, i) => <div key={i} style={{ position: "absolute", left: 60, top: y, width: [680, 620, 660, 560, 640, 500][i], height: 14, background: "#CCCCCC" }} />)}
          <svg style={{ position: "absolute", left: 60, top: 480, display: FIN.mode === "signee" ? "block" : "none" }} width={560} height={200} viewBox="0 0 560 200"><path d={SIGNATURE} fill="none" stroke={COUL.encre} strokeWidth={12} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - trace} /></svg>
          <div style={{ position: "absolute", left: 60, top: 650, width: 420, height: 8, background: COUL.encre }} />
        </div>
      </div>
      <div style={{ position: "absolute", left: ENV.x, top: ENV.y + offEnv, width: ENV.w, height: ENV.h, zIndex: 1 }}>
        <div style={{ position: "absolute", inset: 0, background: COUL.rose, border: `8px solid ${COUL.encre}`, borderRadius: 26, boxShadow: `12px 12px 0 ${COUL.encre}`, boxSizing: "border-box" }} />
      </div>
      <svg style={{ position: "absolute", left: ENV.x, top: ENV.y + offEnv, zIndex: 3 }} width={ENV.w} height={ENV.h} viewBox="0 0 800 520">
        <polygon points="8,190 400,410 792,190 792,512 8,512" fill={COUL.rose} {...trait} />
      </svg>
      <svg style={{ position: "absolute", left: ENV.x, top: ENV.y + offEnv, zIndex: echelleFlap > 0 ? 4 : 1, transform: `scaleY(${echelleFlap})`, transformOrigin: "50% 0%" }} width={ENV.w} height={ENV.h} viewBox="0 0 800 520">
        <polygon points="8,8 792,8 400,330" fill="#FF6FA6" {...trait} />
      </svg>
    </>
  );
};

const Tampon: React.FC<{ t: number }> = ({ t }) => {
  const p = progC(t, T_TAMPON, 0.35, courbes.sortie);
  if (p <= 0) return null;
  return (
    <div style={{ position: "absolute", left: TAMPON.x, top: TAMPON.y, width: TAMPON.d, height: TAMPON.d, borderRadius: "50%", background: COUL.jaune, border: `10px solid ${COUL.encre}`, boxShadow: `12px 12px 0 ${COUL.encre}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", font: `900 ${FIN.tampon.length > 6 ? 38 : 60}px/1 ${DISPLAY}`, color: COUL.encre, opacity: Math.min(1, p * 4), transform: `rotate(-14deg) scale(${2.2 - 1.2 * p})`, zIndex: 6 }}>{FIN.tampon}</div>
  );
};

/** Scène 7 : le « 1 » géant et ses confettis disparaissent, l'enveloppe s'ouvre, le contrat apparaît et se signe, le tampon SIGNÉ grandit vers la scène 8. Fond orange. */
export const S7V2: React.FC<{ musique: boolean }> = ({ musique }) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps / SLOW;
  const titre = prog(t, 0.1, 0.7);
  const sous = prog(t, 1.2, 0.7);
  return (
    <div style={{ position: "absolute", inset: 0, background: FOND, color: COUL.encre, overflow: "hidden" }}>
      <Polices />
      <Un t={t} />
      <div style={{ position: "absolute", left: MARGE_G, top: 100, width: 936, font: `900 86px/1.02 ${DISPLAY}`, textTransform: "uppercase", opacity: titre, transform: `translateY(${(1 - titre) * 30}px)`, zIndex: 8 }}>{FIN.titre}</div>
      <div style={{ position: "absolute", left: MARGE_G, top: 300, font: `800 48px/1.15 ${LABEL}`, opacity: sous, transform: `translateY(${(1 - sous) * 24}px)`, zIndex: 8 }}>{FIN.sous}</div>
      <Contrat t={t} />
      <Tampon t={t} />
      <Sources left={MARGE_G} top={1700} texte={`n = ${TOTAL} · ${ANNEE}`} opacity={prog(t, 0.8, 0.7)} />
      <Grandit t={t} debut={T_G} duree={1.0} de={{ x: TAMPON.x, y: TAMPON.y, w: TAMPON.d, h: TAMPON.d }} couleur={COUL.jaune} rayon={TAMPON.d / 2} />
      {musique ? <Audio src={staticFile("wrap/Brain-Dance.mp3")} startFrom={Math.round((DECALAGE_MUSIQUE_S + DEBUT_GLOBAL_S) * fps)} volume={(fr) => interpolate(fr / fps, [(T_G + 0.3) * SLOW, (T_G + 1.0) * SLOW], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.linear })} /> : null}
    </div>
  );
};
