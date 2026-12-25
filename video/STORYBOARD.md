# Storyboard: P.O.T.R.O., full build

One 16:9 YouTube video, 1920 x 1080 at 30 fps, about 7 to 9 minutes once the footage is in.
The data is `src/timeline.ts`; this page is the idea behind it.

## Concept

**"2 motors, 4 legs, no servos."** A walking robot that looks complicated and is not: two toy
motors, a linkage from the 1990s and a printed chain. The video proves it walks in the first
12 seconds, explains why in 20, then builds it in the same six steps as the manual, so a viewer
can follow with the PDF open.

- **Voice:** short lines in English, one idea each, about 45 seconds of talking in total. Hands
  and parts do the rest. Lines are in `SHOTLIST.md`.
- **Look:** the assembly manual, moving. White and pale grey grounds, blue for structure, yellow
  for the step you are on, orange and slate for the robot. Screws keep their colour code.
- **Rule:** every build step shows the manual's picture of that step in the corner, so the
  footage never has to explain which part is which.

## Reads

| When | Segment | The viewer must understand |
| --- | --- | --- |
| 0:00 | Hook (footage) | It really walks. I want to know how |
| 0:12 | Title card | What this is and who made it |
| 0:17 | How it works (code) | One crank turn is one step; diagonal legs step almost as one; two motors and two chains drive it |
| 0:36 | Parts (code) + printing (footage) | It is mostly printed, and the bought parts are cheap and common |
| 0:58 | Fit tests T1 to T3, the motor on the scale, inserts | Test small before printing big |
| 1:48 | A Drive unit | The drive is built on the bench as one piece |
| 2:22 | B Keel | Bearings, posts, drive in, cranks on, arrows checked |
| 3:26 | C Leg | A leg is pins, washers and screws; build four |
| 4:20 | D Legs on | The crank pin stack order; turning one crank moves all four legs |
| 5:04 | E Deck + wiring card | Three boards, six signal wires |
| 5:51 | F Battery | A thin spacer, then the pack |
| 6:15 | G Hull | Chin, head, two white masses and the black spine between them; orange livery. Done |
| 7:19 | First walk (footage) | The feet-in-the-air test, then it walks |
| 7:43 | One tooth (code, then footage) | Same parts, one tooth of chain: the feet stop fighting. First the calculation, then the real floor |
| 8:22 | One tooth, measured (code) | Real numbers from `docs/bench/results.json`, with their date |
| 8:31 | End card | Where to get everything |

Times are with every slot at its placeholder length; `pnpm docs` rewrites the real ones into
`SHOTLIST.md` and `YOUTUBE.md`.

## The one tooth chapter

The payoff for the viewer who builds along: a real problem, a free fix, and proof.

- **Two kinds of numbers, never mixed.** The first card says "Calculated, not measured" on screen. The last card
  shows only what the bench gave, and says "not measured yet" in every cell that has nothing. Do not publish
  the video with an empty cell: measure it, or take the card out of `src/timeline.ts`.
- **If the bench says something else**, the video says that. "The computer was wrong" is a better video than a
  hidden result. Change the lines in `src/timeline.ts`.
- **Filming:** the camera does not move between the runs, so the two walks can be shown side by side.
  How to run the test: [`docs/bench`](../docs/bench/README.md).

## On-screen assets (all drawn in code)

| Asset | Where | File |
| --- | --- | --- |
| Step badge and title | top-left of every build step | `src/kit/overlays.tsx` `StepBadge` |
| "You need" chips, screws colour-coded | bottom-left, first 8 s of a step | `NeedChips` |
| Manual picture of the step | bottom-right | `ManualPic` |
| Chapter bar | top edge, whole video | `ChapterBar` |
| Name strap | hook, 1 to 6 s | `LowerThird` |
| Leg and drive figures | How it works | `../docs/figures/figs/linkage.mjs`, `drivetrain.mjs` |
| The two linkages walking, in step and one tooth back | One tooth | `src/scenes/OneTooth.tsx`, numbers from `sim/scrub.py --video` |
| Measured numbers card | One tooth | `src/scenes/OneTooth.tsx`, numbers from `docs/bench/results.json` |
| Title, chapter, parts, wiring, end cards | between footage | `src/kit/cards.tsx` |
| Thumbnail 1280 x 720 | upload | `src/kit/Thumbnail.tsx` |

## Filming notes

- Camera above the table looking down for build steps, on a plain light surface. Hands in from
  the bottom of the frame.
- Keep the top-left and both bottom corners free of anything important: overlays sit there.
- One step per clip. Start recording, wait a second, do the step once, slowly, wait a second.
- The hook and the last clip decide whether anyone watches: low angle, robot walking towards or
  across the camera, good light.
