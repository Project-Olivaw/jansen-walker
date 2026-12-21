/** What this video is about: names, links, thumbnail words, the parts card, the YouTube text. */
import { Project } from "./kit/types";

export const PROJECT: Project = {
  slug: "jansen-walker",
  name: "Jansen Walker",
  titleLines: ["Jansen", "Walker"],
  kicker: "Full build guide",
  author: "Juan Manuel Young Hoyos",
  handle: "@Youngermaster",
  org: "Project Olivaw",
  repo: "github.com/Project-Olivaw/jansen-walker",
  links: [
    { what: "Models, manual, parts list", url: "github.com/Project-Olivaw/jansen-walker" },
    { what: "Firmware", url: "github.com/Project-Olivaw/olivaw-fw" },
    { what: "Phone app", url: "github.com/Project-Olivaw/olivaw-pilot" },
  ],
  hero: "hero",
  map: "map",
  thumb: { lines: ["2 MOTORS", "4 LEGS"], badge: "NO SERVOS" },
  parts: {
    items: [
      ["part-chassis", "1", "chassis"], ["part-coupler", "4", "couplers"], ["part-crank", "4", "cranks"], ["part-chain_link", "52", "chain links"],
      ["part-upper_triangle_L", "8", "triangles"], ["part-bar_k_L", "16", "bars"], ["part-brg_627", "12", "bearings"], ["part-tt_motor", "2", "TT motors"],
    ],
    footer: "plus an ESP32, an L298N, an MP1584EN 5 V buck, 52 M3 screws and inserts · full list in the manual",
  },
  youtube: {
    titles: [
      "I built a walking robot with 2 cheap motors (no servos)",
      "This 3D printed robot walks with only 2 motors",
      "Jansen linkage walker: full build guide (3D printed, ESP32)",
    ],
    about:
      "A four-leg walking robot with Jansen-linkage legs, two TT gearmotors and two printed chains. No servos.\nEverything is free and open: models, assembly manual (PDF), firmware and the phone app.",
    partsLine:
      "Parts: 2 TT gearmotors (dual shaft), ESP32 DevKit V1, L298N, MP1584EN 5 V buck, 3S LiPo, 4 x 627ZZ and 8 x 623ZZ bearings, M3 screws and heat-set inserts. White PETG body, orange PLA+ legs, black PETG drive, black TPU feet.",
    tags: "jansen linkage, walking robot, strandbeest, 3d printed robot, esp32, l298n, tt motor, quadruped, robot build, heat set inserts",
  },
};
