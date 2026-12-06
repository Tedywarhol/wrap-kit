import React from "react";
import { Composition } from "remotion";
import { H, W } from "./tokens";
import { S1V2 } from "./S1V2";
import { S2V2 } from "./S2V2";
import { S3V2 } from "./S3V2";
import { S4Carrousel } from "./S4Carrousel";
import { S5V2 } from "./S5V2";
import { S6V2 } from "./S6V2";
import { S7V2 } from "./S7V2";
import { S8V2 } from "./S8V2";

export const RootWrap: React.FC = () => (
  <>
    <Composition id="Scene1V2" component={S1V2} durationInFrames={370} fps={60} width={W} height={H} defaultProps={{ musique: false }} />
    <Composition id="Scene2V2" component={S2V2} durationInFrames={608} fps={60} width={W} height={H} defaultProps={{ musique: false }} />
    <Composition id="Scene3V2" component={S3V2} durationInFrames={647} fps={60} width={W} height={H} defaultProps={{ musique: false }} />
    <Composition id="Scene4Carrousel" component={S4Carrousel} durationInFrames={726} fps={60} width={W} height={H} defaultProps={{ musique: false }} />
    <Composition id="Scene5V2" component={S5V2} durationInFrames={583} fps={60} width={W} height={H} defaultProps={{ musique: false }} />
    <Composition id="Scene6V2" component={S6V2} durationInFrames={726} fps={60} width={W} height={H} defaultProps={{ musique: false }} />
    <Composition id="Scene7V2" component={S7V2} durationInFrames={636} fps={60} width={W} height={H} defaultProps={{ musique: false }} />
    <Composition id="Scene8V2" component={S8V2} durationInFrames={504} fps={60} width={W} height={H} defaultProps={{ musique: false }} />
  </>
);
