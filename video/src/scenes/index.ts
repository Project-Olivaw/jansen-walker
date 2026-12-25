/** Scenes only this video has. A card in the timeline names one of them in its `card` field. */
import React from "react";

import { Card } from "../kit/types";
import { ToothCard, ToothNumbers } from "./OneTooth";

// The "how it works" drawing that lived here is now the linkage and drivetrain figures
// (docs/figures/), played by the kit's figure cards.
export const SCENES: Record<string, React.FC<{ card: Card; dur: number }>> = { tooth: ToothCard, "tooth-numbers": ToothNumbers };
