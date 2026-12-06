import React, { useEffect, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";

const CSS = `
@font-face{font-family:Unbounded;src:url(${staticFile("wrap/Unbounded-variable.ttf")}) format("truetype");font-weight:200 900;}
`;

/** Charge Anton et Archivo avant tout rendu d'image. */
export const Polices: React.FC = () => {
  const [poignee] = useState(() => delayRender("polices du Wrap"));
  useEffect(() => {
    Promise.all([document.fonts.load("900 100px Unbounded"), document.fonts.load("700 40px Unbounded")])
      .then(() => continueRender(poignee))
      .catch((e: unknown) => cancelRender(e));
  }, [poignee]);
  return <style>{CSS}</style>;
};
