import { useEffect, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";

export type Entreprise = { nom: string; n: number; logo?: string };

/** Charge la liste des entreprises (public/wrap/entreprises.json, hors git : données personnelles). */
export function useEntreprises(): Entreprise[] | null {
  const [liste, setListe] = useState<Entreprise[] | null>(null);
  const [poignee] = useState(() => delayRender("liste des entreprises"));
  useEffect(() => {
    Promise.all([
      fetch(staticFile("wrap/entreprises.json")).then((r) => r.json() as Promise<[string, number][]>),
      fetch(staticFile("wrap/logos.json")).then((r) => r.json() as Promise<Record<string, string>>),
    ])
      .then(([j, logos]) => {
        setListe(j.map(([nom, n]) => ({ nom, n, logo: logos[nom] })));
        continueRender(poignee);
      })
      .catch((e: unknown) => cancelRender(e));
  }, [poignee]);
  return liste;
}
