# Bench: two tests with real numbers

The chains go on one tooth back because a calculation says so
([why](../design/2026-12-foot-scrub.md)). These two tests say if it is true. The numbers go into
[`results.json`](results.json), and the video shows them. **Until a number is there, the video says "not measured
yet".** Write what you read, also when it is worse than you hoped.

## 1. How strong are the motors? Ten minutes, before anything is built

You need: a TT motor, a kitchen scale, a lever, a 6 V supply (four AA cells are fine), a clamp.

1. Fix a lever to the motor shaft: a crank on a coupler with a strip screwed to it works. Mark a point
   exactly **50 mm** from the middle of the shaft.
2. Clamp the motor so that the mark presses straight down on the scale, with the lever level.
3. Set the scale to zero. Power the motor **for one second** and read the grams. Let it cool for a minute.
4. Three times. Write the middle one. Then the other motor.

Measure the voltage while it pushes: a weak supply drops, and the number means nothing without it.

| The scale reads | It means |
| --- | --- |
| under 100 g | far below what sellers say. Try another motor before building |
| about 160 g | the quoted 0.078 Nm. Walks in about half of the simulated cases |
| 300 g or more | good: 8 of 10 |

`torque in Nm = grams x 0.00049` for a 50 mm lever.

## 2. One tooth back against in step. An hour, before the hull goes on

Do it at the manual's "First run", when the robot walks but the hull is not on yet. The order matters:
**one tooth back, in step, one tooth back again.** If the first and the last agree, the difference in the
middle is the chains and not the battery or your floor.

**To move the chains:** take out the four deck screws and lay the deck beside the robot, wires on. Push one pin
out of each chain. Turn the rear axle by its cranks one tooth, 36 degrees. Close both chains. Look from the
left side with the front crank level and pointing back:

| | The rear crank |
| --- | --- |
| one tooth back (as built) | points back and down |
| in step | level, like the front one |

**Each time:**

1. Write the battery voltage. Start with a full pack.
2. Two lines on the floor, 1 m apart, same floor for all runs.
3. Phone on something solid, square to the path, about 2 m away, 60 pictures a second. Leave it there for all
   the runs: the video puts them side by side.
4. Full stick, from standing still. Three runs. If it does not get to the second line in 20 s, stop it and write
   how far it got.
5. With the IMU fitted: `twin record --udp --name one-tooth-back` in olivaw-twin, one file for each run. It gives
   the tilt and the stops.

A run is `{ "mm": 1000, "s": 9.4 }`. A full entry:

```json
"one_tooth_back": { "battery_v": 12.4, "runs": [{ "mm": 1000, "s": 9.4 }], "tilt_deg": 7.5, "stops": 0 }
```

(Those are made-up numbers to show the form.)

`stops` counts how often it stood still although the motors were pushing. As drawn, the calculation expects it
to get stuck at the same point of every turn.

Then: `cd video && pnpm dev`, card "One tooth, measured".

## If it is not better

Then the calculation is wrong, and that is worth knowing. Put the chains the way that walked best, change
`rear_chain_teeth_back` in `hardware/params.toml`, and say so in the design note. The recorded runs show
where the simulation is wrong: `twin twin <run>`.
