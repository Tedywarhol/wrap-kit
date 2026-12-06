import React from "react";
import { prog } from "./anim";

const CHEMIN = "M8 70 C 70 18, 140 108, 215 58 S 330 12, 395 62 S 520 112, 598 48 S 690 20, 752 66 S 850 100, 892 42";

/** Trait main levée qui se trace (stroke-dashoffset, déterministe). */
export const Trait: React.FC<{ t: number; debut: number; couleur: string; style?: React.CSSProperties }> = ({ t, debut, couleur, style }) => (
  <svg viewBox="0 0 900 120" width={888} height={118} style={{ position: "absolute", ...style }} fill="none">
    <path d={CHEMIN} pathLength={1} stroke={couleur} strokeWidth={9} strokeLinecap="round" strokeDasharray={1} strokeDashoffset={1 - prog(t, debut, 0.9)} />
  </svg>
);
