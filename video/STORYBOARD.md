# Storyboard: Jansen Walker, full build

One 16:9 YouTube video, 1920 x 1080 at 30 fps, about 6 to 8 minutes once the footage is in.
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
| 0:17 | How it works (code) | One crank turn is one step; diagonal legs pair up; two motors and two chains drive it |
| 0:39 | Parts (code) + printing (footage) | It is mostly printed, and the bought parts are cheap and common |
| 1:01 | Fit tests T1 to T3, inserts | Test small before printing big |
| 1:41 | A Drive unit | The drive is built on the bench as one piece |
| 2:12 | B Keel | Bearings, posts, drive in, cranks on, arrows checked |
| 3:19 | C Leg | A leg is pins, washers and screws; build four |
| 4:13 | D Legs on | The crank pin stack order; turning one crank moves all four legs |
| 4:57 | E Deck + wiring card | Three boards, six signal wires |
| 5:41 | F Battery | A thin spacer, then the pack |
| 6:05 | G Hull | Chin, head, two white masses and the black spine between them; orange livery. Done |
| 7:09 | First walk (footage) | The feet-in-the-air test, then it walks |
| 7:33 | End card | Where to get everything |

Times are with every slot at its placeholder length; `pnpm docs` rewrites the real ones into
`SHOTLIST.md` and `YOUTUBE.md`.

## On-screen assets (all drawn in code)

| Asset | Where | File |
| --- | --- | --- |
| Step badge and title | top-left of every build step | `src/kit/overlays.tsx` `StepBadge` |
| "You need" chips, screws colour-coded | bottom-left, first 8 s of a step | `NeedChips` |
| Manual picture of the step | bottom-right | `ManualPic` |
| Chapter bar | top edge, whole video | `ChapterBar` |
| Name strap | hook, 1 to 6 s | `LowerThird` |
| Leg and gait animation | How it works | `src/kit/Linkage.tsx`, `src/scenes/HowItWorks.tsx` |
| Title, chapter, parts, wiring, end cards | between footage | `src/scenes/Cards.tsx` |
| Thumbnail 1280 x 720 | upload | `src/Thumbnail.tsx` |

## Filming notes

- Camera above the table looking down for build steps, on a plain light surface. Hands in from
  the bottom of the frame.
- Keep the top-left and both bottom corners free of anything important: overlays sit there.
- One step per clip. Start recording, wait a second, do the step once, slowly, wait a second.
- The hook and the last clip decide whether anyone watches: low angle, robot walking towards or
  across the camera, good light.
