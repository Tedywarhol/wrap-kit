import React from "react";
import { Audio, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { CARTES_COUL, COUL, DISPLAY, LABEL, MARGE_G } from "./tokens";
import { Sources } from "./Sources";
import { Grandit } from "./Grandit";
import { courbes, prog, progC, LENT } from "./anim";
const SLOW = LENT[3];
import { ANNEE, ICONES_SECTEURS, MAX_SECTEUR, SECTEURS, TEXTES, TOTAL } from "./data";
import { Polices } from "./Polices";
import { Icone, TypeIcone } from "./Icones";
import { DECALAGE_MUSIQUE_S } from "./S1V2";

const BATT = 60 / 127;
const DEBUT_GLOBAL_S = 12; // scène 1 (3 s) + scène 2 (9 s)
const RESTE = DEBUT_GLOBAL_S - DECALAGE_MUSIQUE_S;
const BEAT0 = Math.ceil(RESTE / BATT) * BATT - RESTE;
const temps = (k: number): number => BEAT0 + k * BATT;
const ICONES: TypeIcone[] = ICONES_SECTEURS;
const REVELATION = [temps(10), temps(7), temps(5), temps(3), temps(1)]; // rang 1 à 5 (le n°1 après une pause)
const T_MORPH = temps(14); // le podium reste lisible environ 1,4 s avant de se transformer en cartes
const T_POUSSE = temps(21) - 0.12;
const T_RECAP = T_MORPH + 1.5; // les cartes se confirment une à une pendant la tenue (aucune boucle)

type Rect = { x: number; y: number; w: number; h: number };
const CARTES: Rect[] = [{ x: 72, y: 400, w: 888, h: 430 }, { x: 72, y: 870, w: 435, h: 360 }, { x: 525, y: 870, w: 435, h: 360 }, { x: 72, y: 1260, w: 435, h: 360 }, { x: 525, y: 1260, w: 435, h: 360 }];
const ORDRE_PODIUM = [3, 1, 0, 2, 4]; // du plus à gauche au plus à droite
const BASE = 1470;
const podium = (i: number): Rect => {
  const h = (SECTEURS[i].n / MAX_SECTEUR) * 800;
  return { x: 72 + ORDRE_PODIUM.indexOf(i) * 179, y: BASE - h, w: 170, h };
};
const lerp = (a: number, b: number, p: number): number => a + (b - a) * p;
const borne = (x: number): number => Math.max(0, Math.min(1, x));

const Element: React.FC<{ i: number; t: number }> = ({ i, t }) => {
  const s = SECTEURS[i];
  const prem = i === 0;
  const entree = progC(t, REVELATION[i], prem ? 1.1 : 0.9, prem ? Easing.out(Easing.back(1.1)) : courbes.sortie);
  if (entree <= 0) return null;
  const rang = 4 - i; // le 5e rang part le premier
  const m = progC(t, T_MORPH + rang * 0.12, 0.9, courbes.deplacement);
  const pod = podium(i);
  const car = CARTES[i];
  const flot = 0; // pas de mouvement décoratif (porte 6.2)
  const hauteurPod = pod.h * Math.min(entree, 1.08);
  const base: Rect = { x: pod.x, y: BASE - hauteurPod, w: pod.w, h: hauteurPod };
  const r: Rect = { x: lerp(base.x, car.x, m), y: lerp(base.y, car.y, m) + flot, w: lerp(base.w, car.w, m), h: lerp(base.h, car.h, m) };
  const colonne = 1 - borne(m * 4);
  const carte = borne((m - 0.5) * 2);
  const fond = CARTES_COUL[i];
  const u = borne((t - (T_RECAP + rang * 0.3)) / 0.3);
  const pulse = 1 + 0.035 * Math.sin(Math.PI * u);
  return (
    <>
      <div style={{ position: "absolute", left: r.x, top: r.y, width: r.w, height: r.h, background: fond, border: `8px solid ${COUL.encre}`, borderRadius: lerp(0, 26, m), boxShadow: `${lerp(0, 12, m)}px ${lerp(0, 12, m)}px 0 ${COUL.encre}`, transform: `scale(${pulse})`, boxSizing: "border-box", overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 0, top: 14, width: "100%", textAlign: "center", opacity: colonne, font: `900 ${prem ? 84 : 64}px/1 ${DISPLAY}`, color: COUL.encre }}>{Math.round(s.n * borne(entree))}</div>
        <div style={{ opacity: carte, color: COUL.encre }}>
          <div style={{ position: "absolute", left: 26, top: 14, font: `900 ${prem ? 90 : 66}px/1 ${DISPLAY}` }}>{i + 1}</div>
          <div style={{ position: "absolute", right: 26, top: 20 }}><Icone type={ICONES[i]} taille={prem ? 180 : 130} fond={prem ? COUL.blanc : COUL.jaune} /></div>
          <div style={{ position: "absolute", left: 26, top: prem ? 190 : 158, width: car.w - 60, font: `800 ${prem ? 42 : 27}px/1.15 ${LABEL}` }}>{s.nom}</div>
          <div style={{ position: "absolute", right: 26, bottom: 10, font: `900 ${prem ? 128 : 84}px/1 ${DISPLAY}` }}>{s.n}</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: r.x + 25, top: r.y - 140, opacity: colonne * borne(entree * 2) }}><Icone type={ICONES[i]} taille={120} /></div>
      <div style={{ position: "absolute", left: pod.x - 4, top: BASE + 18, width: pod.w + 8, textAlign: "center", opacity: colonne * borne(entree * 2), font: `800 20px/1.15 ${LABEL}`, color: COUL.blanc }}>{s.nom}</div>
    </>
  );
};

/** Scène 3 (12 à 23 s) : le top 5 des secteurs : un podium qui devient des cartes à collectionner. Fond cobalt. */
export const S3V2: React.FC<{ musique: boolean }> = ({ musique }) => {
  const { fps } = useVideoConfig();
  const t = useCurrentFrame() / fps / SLOW;
    const entreeTitre = prog(t, 0.1, 0.8);
  return (
    <div style={{ position: "absolute", inset: 0, background: COUL.cobalt, color: COUL.blanc, overflow: "hidden" }}>
      <Polices />
      <div style={{ position: "absolute", inset: 0, }}>
        <div style={{ position: "absolute", left: MARGE_G, top: 100, width: 936, font: `900 76px/1.05 ${DISPLAY}`, textTransform: "uppercase", opacity: entreeTitre, transform: `translateY(${(1 - entreeTitre) * 30}px)` }}>{TEXTES.secteurs_titre}</div>
        {SECTEURS.map((_, k) => <Element key={k} i={4 - k} t={t} />)}
        <Sources left={MARGE_G} top={1690} texte={`n = ${TOTAL} · ${ANNEE}`} opacity={progC(t, T_MORPH + 1.0, 0.6, courbes.sortie)} />
      </div>
      <Grandit t={t} debut={T_POUSSE} de={CARTES[0]} couleur={COUL.jaune} />
      {musique ? <Audio src={staticFile("wrap/Brain-Dance.mp3")} startFrom={Math.round((DECALAGE_MUSIQUE_S + DEBUT_GLOBAL_S) * fps)} volume={(fr) => interpolate(fr / fps, [11.2 * SLOW, 11.7 * SLOW], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} /> : null}
    </div>
  );
};
