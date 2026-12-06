import React from "react";
import { COUL, DISPLAY } from "./tokens";
import { progC, courbes } from "./anim";

const HAUTEUR = 400;
const LARGEUR_CHIFFRE = 285;

/** Compteur à chiffres qui roulent (un rouleau par chiffre, départs décalés), déjà en mouvement à la 1re image. */
export const Odometre: React.FC<{ valeur: string; t: number; left: number; top: number }> = ({ valeur, t, left, top }) => (
  <div style={{ position: "absolute", left, top, display: "flex", height: HAUTEUR, overflow: "hidden", color: COUL.encre }}>
    {valeur.split("").map((c, i) => {
      const cible = Number(c);
      const p = progC(t, 0, 0.8 + i * 0.08, courbes.sortie);
      const pos = cible + 20 * (1 - p);
      const vitesse = 1 - p;
      const bande = Array.from({ length: 31 }, (_, k) => (k % 10));
      return (
        <div key={i} style={{ width: LARGEUR_CHIFFRE, height: HAUTEUR, overflow: "hidden", position: "relative" }}>
          <div style={{ position: "absolute", left: 0, top: 0, transform: `translateY(${-pos * HAUTEUR}px) scaleY(${1 + 0.12 * vitesse})`, transformOrigin: "50% 50%" }}>
            {bande.map((d, k) => (
              <div key={k} style={{ height: HAUTEUR, textAlign: "center", font: `900 330px/${HAUTEUR}px ${DISPLAY}` }}>{d}</div>
            ))}
          </div>
        </div>
      );
    })}
  </div>
);
