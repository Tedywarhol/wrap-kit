import React from "react";
import { pop } from "./anim";

const BANDES = 9;
const PAR_BANDE = 12;
const TOTAL_ENV = BANDES * PAR_BANDE;
const TEMPS_BATTEMENT = 60 / 127; // tempo estimé de Brain Dance (à affiner)
const TONS = ["#FFFFFF", "#FF5FA2", "#2BE0A5", "#6B7BFF"] as const;
// Permutation fixe et éparpillée (pas d'aléatoire au rendu).
const ORDRE = Array.from({ length: TOTAL_ENV }, (_, i) => (i * 43 + 7) % TOTAL_ENV);

const Enveloppe: React.FC<{ fond: string; echelle: number }> = ({ fond, echelle }) => (
  <svg width={210} height={140} viewBox="0 0 210 140" style={{ flex: "none", transform: `scale(${echelle})` }}>
    <rect x={4} y={4} width={202} height={132} rx={8} fill={fond} stroke="rgba(17,17,17,.75)" strokeWidth={7} />
    <path d="M6 8 L105 80 L204 8" fill="none" stroke="rgba(17,17,17,.75)" strokeWidth={7} strokeLinejoin="round" />
  </svg>
);

/** Instant d'apparition d'une enveloppe : un pop toutes les 25 ms, un sur trois calé sur un temps fort. */
function instant(rang: number): number {
  const brut = rang * 0.025;
  return rang % 3 === 0 ? Math.ceil(brut / TEMPS_BATTEMENT) * TEMPS_BATTEMENT : brut;
}

/** Fond : bandes obliques d'enveloppes qui défilent (linéaire) et apparaissent une à une. */
export const FondEnveloppes: React.FC<{ t: number }> = ({ t }) => (
  <>
    {Array.from({ length: BANDES }, (_, r) => {
      const sens = r % 2 ? 1 : -1;
      const x = sens * 260 * t - ((r * 137) % 300) - 120;
      return (
        <div key={r} style={{ position: "absolute", left: 0, top: r * 215 - 20, width: 3000, height: 230, display: "flex", alignItems: "center", gap: 20, transform: `translateX(${x}px) rotate(-8deg)` }}>
          {Array.from({ length: PAR_BANDE }, (_, k) => {
            const rang = ORDRE[r * PAR_BANDE + k];
            const fort = rang % 3 === 0 ? 1.12 : 1;
            return <Enveloppe key={k} fond={TONS[(k + r) % 4]} echelle={pop(t - instant(rang)) * fort} />;
          })}
        </div>
      );
    })}
  </>
);
