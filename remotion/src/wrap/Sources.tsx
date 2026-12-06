import React from "react";
import { staticFile } from "remotion";
import { SOURCES } from "./data";
import { COUL, DISPLAY } from "./tokens";

const Logo: React.FC<{ fichier: string; couleur: string; taille: number }> = ({ fichier, couleur, taille }) => (
  <div style={{ width: taille, height: taille, background: couleur, WebkitMask: `url(${staticFile(`wrap/logos/${fichier}.svg`)}) center / contain no-repeat` }} />
);

/** Source des données en logos (Gmail, Notion) plutôt qu'en texte, avec l'année et la base si fournie. */
export const Sources: React.FC<{ left: number; top: number; texte: string; opacity?: number; taille?: number }> = ({ left, top, texte, opacity = 1, taille = 64 }) => (
  <div style={{ position: "absolute", left, top, opacity, display: "flex", alignItems: "center", gap: 20, padding: "14px 26px", background: COUL.blanc, color: COUL.encre, border: `6px solid ${COUL.encre}`, borderRadius: 26, boxShadow: `8px 8px 0 ${COUL.encre}`, font: `800 ${Math.round(taille * 0.55)}px/1 ${DISPLAY}` }}>
    <span>{texte}</span>
    {SOURCES.length > 0 ? <span style={{ width: 6, height: taille, background: COUL.encre }} /> : null}
    {SOURCES.map((x) => <Logo key={x.fichier} fichier={x.fichier} couleur={x.couleur} taille={taille} />)}
  </div>
);
