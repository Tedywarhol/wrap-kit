import { getLength, getPointAtLength } from "@remotion/paths";
import { MAX_MOIS, MOIS } from "./data";

export const BASE = 1500;
export const HAUT_MAX = 760;
export const X_DEBUT = 96;
export const PAS_X = (1080 - 2 * X_DEBUT) / (MOIS.length - 1);
export const px = (i: number): number => X_DEBUT + i * PAS_X;
export const py = (i: number): number => BASE - (MOIS[i] / MAX_MOIS) * HAUT_MAX;

type Pt = [number, number];
const POINTS: Pt[] = MOIS.map((_, i): Pt => [px(i), py(i)]);

/** Courbe de Catmull-Rom convertie en Bézier : le parcours des montagnes russes. */
function chemin(pts: Pt[]): string {
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i - 1] ?? pts[i];
    const b = pts[i];
    const c = pts[i + 1];
    const e = pts[i + 2] ?? c;
    d += ` C ${b[0] + (c[0] - a[0]) / 6} ${b[1] + (c[1] - a[1]) / 6}, ${c[0] - (e[0] - b[0]) / 6} ${c[1] - (e[1] - b[1]) / 6}, ${c[0]} ${c[1]}`;
  }
  return d;
}

export const RAILS = chemin(POINTS);
export const LONGUEUR = getLength(RAILS);
const EMPATTEMENT = 110; // distance entre les deux roues du wagon (px)

/** Fraction de la longueur où la courbe passe à l'abscisse du point i (recherche par balayage). */
export function fractionDe(i: number): number {
  const cible = px(i);
  let meilleur = 0;
  let ecart = Infinity;
  for (let k = 0; k <= 400; k++) {
    const pt = getPointAtLength(RAILS, (k / 400) * LONGUEUR);
    const e = pt ? Math.abs(pt.x - cible) : Infinity;
    if (e < ecart) {
      ecart = e;
      meilleur = k / 400;
    }
  }
  return meilleur;
}

function corde(l: number): number {
  const avant = getPointAtLength(RAILS, Math.min(LONGUEUR, l + EMPATTEMENT / 2));
  const arriere = getPointAtLength(RAILS, Math.max(0, l - EMPATTEMENT / 2));
  if (!avant || !arriere) throw new Error("rail : point introuvable");
  return (Math.atan2(avant.y - arriere.y, avant.x - arriere.x) * 180) / Math.PI;
}

/** Position et inclinaison du wagon : angle de la corde entre ses deux roues, moyenné sur 5 positions voisines pour éviter tout à-coup. */
export function positionWagon(fraction: number): { x: number; y: number; angle: number } {
  const l = Math.max(0, Math.min(1, fraction)) * LONGUEUR;
  const p = getPointAtLength(RAILS, l);
  if (!p) throw new Error("rail : point introuvable");
  const decalages = [-120, -60, 0, 60, 120];
  const angle = decalages.reduce((s, d) => s + corde(Math.max(0, Math.min(LONGUEUR, l + d))), 0) / decalages.length;
  return { x: p.x, y: p.y, angle: Math.max(-55, Math.min(55, angle)) };
}
