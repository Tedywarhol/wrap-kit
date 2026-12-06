export const W = 1080;
export const H = 1920;
export const FPS = 30;
export const COUL = {
  papier: "#EFEBDD",
  encre: "#111111",
  jaune: "#FFC400",
  cobalt: "#1428FF",
  rose: "#FF2E7E",
  vert: "#00D68F",
  corail: "#FF5A1F",
  gris: "#9A978C",
  blanc: "#FFFFFF",
} as const;
export const DISPLAY = "Unbounded, Impact, sans-serif";
export const LABEL = "Unbounded, Arial, sans-serif";
/** Marges d'écran (hypothèse de zone de sécurité des réseaux, non vérifiée). */
export const MARGE_G = 72;
export const LARGEUR = 888;
export const SOURCE = "Source : mes emails et mon suivi, du 8 janvier au 19 novembre 2026";

/** Palette des cartes (porte 2026-12-05 : une couleur secondaire vive par scène). */
export const CARTES_COUL = ["#FFC400", "#FF2E7E", "#00D68F", "#FFFFFF", "#FF5A1F"] as const;
