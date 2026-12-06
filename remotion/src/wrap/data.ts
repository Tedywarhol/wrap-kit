// Données du Wrap : tout vient de remotion/wrap.props.json, produit par `python wrap props` (jamais écrit à la main).
import props from "../../wrap.props.json";
import type { TypeIcone } from "./Icones";

export const TOTAL: number = props.total;
export const ANNEE: number = props.annee;
export const STATUTS = props.statuts;
export const SOURCES_TEXTE: string = String(props.annee);
export const MOIS: readonly number[] = props.mois.map((m) => m.n);
export const NOMS_MOIS: readonly string[] = props.mois.map((m) => m.court);
export const LETTRES_MOIS: readonly string[] = props.mois.map((m) => m.lettre);
export const MAX_MOIS: number = Math.max(...MOIS);
export const I_PIC_MOIS: number = MOIS.indexOf(MAX_MOIS);
export const NOM_MOIS_PIC: string = props.mois[I_PIC_MOIS].long;
export const SECTEURS: readonly { nom: string; n: number }[] = props.secteurs;
export const MAX_SECTEUR: number = SECTEURS[0].n;
export const NOTE_SECTEURS: string = props.noteSecteurs;
export const JOURS_SEMAINE: readonly { nom: string; long: string; n: number }[] = props.jours;
export const I_PIC_JOUR: number = JOURS_SEMAINE.reduce((m, j, i, a) => (j.n > a[m].n ? i : m), 0);
export const MAX_JOUR: number = JOURS_SEMAINE[I_PIC_JOUR].n;
export const ENTREPRISES_N: number = props.entreprisesN;
export const SECTEURS_N: number = props.secteurs.length;
export const TEXTES = props.textes;

const MOTS_ICONES: [TypeIcone, RegExp][] = [["tech", /tech|num[ée]rique|informatique|logiciel/i], ["conseil", /conseil|audit|service/i], ["commerce", /commerce|distribution|retail|vente/i],
  ["banque", /banque|assurance|finance/i], ["immo", /immobilier|construction|btp/i]];
/** Une icône différente par secteur : d'abord par mot-clé, puis les icônes restantes dans l'ordre. */
export const ICONES_SECTEURS: TypeIcone[] = props.categorie !== "secteurs" ? SECTEURS.map(() => "etoile" as TypeIcone) : (() => {
  const prises = new Set<TypeIcone>();
  const choix: (TypeIcone | null)[] = SECTEURS.map((s) => {
    const t = MOTS_ICONES.find(([ic, re]) => re.test(s.nom) && !prises.has(ic))?.[0] ?? null;
    if (t) prises.add(t);
    return t;
  });
  const libres = MOTS_ICONES.map(([ic]) => ic).filter((ic) => !prises.has(ic));
  return choix.map((c) => c ?? libres.shift() ?? "tech");
})();
export const AVEC_ENTREPRISE: number = props.avecEntreprise;
export const SANS_ENTREPRISE: number = props.sansEntreprise;
export const UNE_SEULE: number = props.uneSeule;
export const SIGNATURE = props.signature;
export const PROFIL = props.profil;
export const SOURCES: readonly { fichier: string; couleur: string }[] = props.sources;
