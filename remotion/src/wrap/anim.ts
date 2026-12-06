import { Easing, interpolate } from "remotion";
import { FPS } from "./tokens";

export const expoOut = Easing.bezier(0.16, 1, 0.3, 1);
export const sec = (s: number): number => Math.round(s * FPS);

/** Progression 0..1 d'une animation commençant à `debut` (s) et durant `duree` (s), courbe expo-out. */
export function prog(t: number, debut: number, duree: number): number {
  return interpolate(t, [debut, debut + duree], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: expoOut,
  });
}

/** Comptage de 0 à `cible`. */
export function compte(cible: number, t: number, debut: number, duree: number): number {
  return Math.round(cible * prog(t, debut, duree));
}

/** Progression linéaire bornée (pour fondus). */
export function lin(t: number, debut: number, duree: number): number {
  return interpolate(t, [debut, debut + duree], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
}

export const courbes = {
  sortie: Easing.bezier(0.23, 1, 0.32, 1),
  deplacement: Easing.bezier(0.77, 0, 0.175, 1),
};

/** Progression 0..1 avec la courbe choisie. */
export function progC(t: number, debut: number, duree: number, easing: (x: number) => number): number {
  return interpolate(t, [debut, debut + duree], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });
}

/** Pop : échelle 0 vers 1 en 0,25 s avec un léger dépassement (environ 7 %). */
export function pop(x: number): number {
  if (x <= 0) return 0;
  if (x >= 0.25) return 1;
  const p = x / 0.25;
  const c = 1.4;
  return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2);
}

/** Ralentissement global des scènes (réglage du rythme) : le temps de scène est le temps réel divisé par SLOW. */
export const SLOW = 1.25;
/** Lenteur par scène (voix off, 2026-12-06) : temps réel = temps de scène x LENT[n]. */
export const LENT: Record<number, number> = { 1: 1.7, 2: 1.2, 3: 1.0, 4: 1.0, 5: 1.0, 6: 1.0, 7: 1.0, 8: 1.0 };
