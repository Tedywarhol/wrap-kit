import React from "react";
import { COUL, DISPLAY, LABEL } from "./tokens";
const COUL_CAL = [COUL.jaune, COUL.vert, COUL.blanc] as const;
import { courbes, progC } from "./anim";
import { I_PIC_MOIS, MOIS, NOMS_MOIS } from "./data";
import { px, py } from "./Rails";

const COLS = 4;
const W = 205;
const H = 365;
const ECART = 22;
const X0 = 72 + (888 - (COLS * W + (COLS - 1) * ECART)) / 2;
const Y0 = 530;
const I_SEPT = I_PIC_MOIS;

/** Centre de la cellule i dans la grille 4 x 3. */
export const cellule = (i: number): { x: number; y: number } => ({
  x: X0 + (i % COLS) * (W + ECART) + W / 2,
  y: Y0 + Math.floor(i / COLS) * (H + ECART) + H / 2,
});

type Props = { t: number; apparition: number; retour: number; dimDebut: number };

/** Les pages de calendrier : elles apparaissent d'abord dans la grille, puis (retour) rejoignent les points de la courbe. */
export const Calendrier: React.FC<Props> = ({ t, apparition, retour, dimDebut }) => (
  <>
    {MOIS.map((v, i) => {
      const a = progC(t, apparition + i * 0.08, 0.5, courbes.sortie);
      if (a <= 0) return null;
      const r = progC(t, retour + i * 0.06, 0.8, courbes.deplacement);
      const c = cellule(i);
      const p = 1 - r; // 1 = dans la grille, 0 = sur le point de la courbe
      const x = px(i) + (c.x - px(i)) * p;
      const y = py(i) - 40 + (c.y - (py(i) - 40)) * p;
      const sept = i === I_SEPT;
      const focus = progC(t, dimDebut, 0.7, courbes.sortie) * (1 - r);
      const echelle = (0.35 + 0.65 * p) * (0.6 + 0.4 * a) * (sept ? 1 + 0.1 * focus : 1);
      const opacite = Math.min(1, a * 2) * (sept ? 1 : 1 - progC(r, 0.7, 0.3, courbes.sortie));
      const flottement = 0; // pas de mouvement décoratif (porte 6.2)
      return (
        <div key={i} style={{ position: "absolute", left: x - W / 2, top: y - H / 2 + flottement, width: W, height: H, background: sept ? COUL.cobalt : COUL_CAL[i % 3], boxShadow: `10px 10px 0 ${COUL.encre}`, border: `7px solid ${COUL.encre}`, borderRadius: 14, boxSizing: "border-box", opacity: opacite * (sept ? 1 : 1 - 0.3 * focus), transform: `rotate(${(i % 2 ? -8 : 8) * (1 - p)}deg) scale(${echelle})`, zIndex: sept ? 2 : 1, overflow: "hidden" }}>
          <div style={{ height: 62, background: COUL.encre, color: COUL.blanc, font: `800 26px/62px ${LABEL}`, textAlign: "center" }}>{NOMS_MOIS[i]}</div>
          <div style={{ font: `900 ${v >= 100 ? 70 : 84}px/${H - 62 - 14}px ${DISPLAY}`, textAlign: "center", color: sept ? COUL.blanc : COUL.encre }}>{v}</div>
        </div>
      );
    })}
  </>
);
