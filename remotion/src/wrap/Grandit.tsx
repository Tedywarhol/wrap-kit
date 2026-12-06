import React from "react";
import { COUL } from "./tokens";
import { courbes, progC } from "./anim";

export type Rect = { x: number; y: number; w: number; h: number };

/** Transition unique du Wrap : un élément coloré de la scène grandit (bords et ombre dure conservés) jusqu'à remplir l'écran ; sa couleur est le fond de la scène suivante. */
export const Grandit: React.FC<{ t: number; debut: number; de: Rect; couleur: string; duree?: number; rayon?: number; enveloppe?: boolean; bord?: string; ombreMax?: number }> = ({ t, debut, de, couleur, duree = 0.8, rayon = 26, enveloppe = false, bord = COUL.encre, ombreMax = 12 }) => {
  const p = progC(t, debut, duree, courbes.deplacement);
  if (p <= 0) return null;
  const l = (a: number, b: number): number => a + (b - a) * p;
  const ombre = ombreMax * (1 - p);
  return (
    <div style={{ position: "absolute", left: l(de.x, 0), top: l(de.y, 0), width: l(de.w, 1080), height: l(de.h, 1920), background: couleur, border: `${8 * (1 - p)}px solid ${bord}`, borderRadius: l(rayon, 0), boxShadow: `${ombre}px ${ombre}px 0 ${COUL.encre}`, boxSizing: "border-box", opacity: Math.min(1, p * 8), zIndex: 50, overflow: "hidden" }}>
      {enveloppe ? (
        <svg width="100%" height="100%" viewBox="0 0 300 200" preserveAspectRatio="none" style={{ opacity: 1 - Math.min(1, p * 4) }}>
          <path d="M10 14 L150 118 L290 14" fill="none" stroke={COUL.encre} strokeWidth={8} strokeLinejoin="round" />
        </svg>
      ) : null}
    </div>
  );
};
