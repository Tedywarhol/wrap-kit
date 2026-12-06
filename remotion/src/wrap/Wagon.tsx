import React from "react";
import { COUL } from "./tokens";

/** Wagon de montagnes russes (roues posées sur le rail au point de la courbe). */
export const Wagon: React.FC<{ x: number; y: number; angle: number; couleur: string }> = ({ x, y, angle, couleur }) => (
  <g transform={`translate(${x} ${y}) rotate(${angle}) translate(-60 -90)`}>
    <rect x={0} y={0} width={120} height={62} rx={14} fill={couleur} stroke={COUL.encre} strokeWidth={8} />
    <circle cx={26} cy={72} r={14} fill={COUL.encre} />
    <circle cx={94} cy={72} r={14} fill={COUL.encre} />
    <circle cx={36} cy={-4} r={15} fill={COUL.blanc} stroke={COUL.encre} strokeWidth={6} />
    <circle cx={84} cy={-4} r={15} fill={COUL.blanc} stroke={COUL.encre} strokeWidth={6} />
  </g>
);
