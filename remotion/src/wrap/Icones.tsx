import React from "react";
import { COUL } from "./tokens";

export type TypeIcone = "tech" | "conseil" | "commerce" | "banque" | "immo" | "etoile";
const I = COUL.encre;

const FORMES: Record<TypeIcone, (f: string) => React.ReactNode> = {
  tech: (f) => (
    <>
      <rect x={22} y={22} width={56} height={56} rx={8} fill={f} stroke={I} strokeWidth={7} strokeLinejoin="round" />
      <rect x={38} y={38} width={24} height={24} fill={I} />
      <path d="M34 8v14M50 8v14M66 8v14M34 78v14M50 78v14M66 78v14M8 34h14M8 50h14M8 66h14M78 34h14M78 50h14M78 66h14" stroke={I} strokeWidth={7} strokeLinecap="round" />
    </>
  ),
  conseil: (f) => (
    <>
      <rect x={12} y={34} width={76} height={52} rx={8} fill={f} stroke={I} strokeWidth={7} strokeLinejoin="round" />
      <path d="M36 34V22h28v12M12 58h76" fill="none" stroke={I} strokeWidth={7} strokeLinejoin="round" />
    </>
  ),
  commerce: (f) => (
    <>
      <path d="M20 34h60l6 54H14z" fill={f} stroke={I} strokeWidth={7} strokeLinejoin="round" />
      <path d="M34 44V28a16 16 0 0132 0v16" fill="none" stroke={I} strokeWidth={7} strokeLinecap="round" />
    </>
  ),
  banque: (f) => (
    <>
      <path d="M8 36L50 12l42 24z" fill={f} stroke={I} strokeWidth={7} strokeLinejoin="round" />
      <path d="M20 46v32M42 46v32M64 46v32M80 46v32M10 86h80" fill="none" stroke={I} strokeWidth={8} strokeLinecap="round" />
    </>
  ),
  etoile: (f) => <path d="M50 8l12 28 30 3-23 20 7 30-26-16-26 16 7-30L8 39l30-3z" fill={f} stroke={I} strokeWidth={7} strokeLinejoin="round" />,
  immo: (f) => (
    <>
      <path d="M10 50L50 14l40 36v38H10z" fill={f} stroke={I} strokeWidth={7} strokeLinejoin="round" />
      <rect x={40} y={58} width={20} height={30} fill={I} />
    </>
  ),
};

/** Pictogramme au trait d'un secteur. */
export const Icone: React.FC<{ type: TypeIcone; taille: number; fond?: string }> = ({ type, taille, fond = COUL.jaune }) => (
  <svg width={taille} height={taille} viewBox="0 0 100 100" style={{ display: "block" }}>{FORMES[type](fond)}</svg>
);
