# POTRO: feet that scrub, and one tooth of chain

**Decision, 25 December 2026: both chains go on one tooth back.** It costs nothing and nothing has to be
printed again. `hardware/params.toml` has it (`rear_chain_teeth_back = 1`), the manual builds it that way
(steps A3 and B6), and the simulation uses it.

**Everything on this page is calculated or simulated. Nothing is measured yet.** The test that decides if it
is right is in [`docs/bench`](../bench/README.md), and the video has a place for its numbers.

## What the torque margin leaves out

`sim/report.py` gives a margin of 1.385 with the hull. It counts one load: lifting the robot.

Feet on the floor at the same time do not move back at the same speed. The hull can only follow one of
them, so the others slide under load, and that energy is lost. The robot also rocks from one set of feet to
the next, and that lifts it more than the leg's path alone says. `python3 sim/scrub.py`, 902 g with the hull,
friction 0.7:

| Chains | Lost to sliding, mean | The hardest moment of a turn | Two motors at stall, over that need |
| --- | --- | --- | --- |
| one tooth forward (+36 degrees) | 62 mNm | 134 mNm | 0.5 |
| in step, as first drawn | 36 mNm | 110 mNm | **0.6** |
| **one tooth back (-36 degrees)** | **9 mNm** | **31 mNm** | **2.1** |
| two teeth back (-72 degrees) | 13 mNm | 56 mNm | 1.2 |

The last column uses the quoted 0.078 Nm per motor, the 55 percent duty cap and half lost in the drivetrain,
as `sim/report.py` does. **Under 1 it gets stuck once every turn**, unless it has enough speed to swing past.
In step the hull also rocks about 8 degrees each way; one tooth back, about 1.

Checked by a second way that shares nothing with it, the full physics of
[olivaw-twin](https://github.com/Project-Olivaw/olivaw-twin), turned slowly:

| | In step | One tooth back |
| --- | --- | --- |
| mean torque | 45 mNm | 12 mNm |
| hardest moment, over 10 degrees | 155 mNm | 32 mNm |

Those are for one turn in six seconds, after the first turn. At half that speed they fall to 42 and 8 mNm on
average, 133 and 28 at the hardest moment: the slower it turns, the closer it comes to the table above, which has
no speed in it.

## One tooth back

The sprockets have 10 teeth, so one tooth is 36 degrees. When the robot walks forward the tops of the
cranks move to the front, and the rear axle runs 36 degrees behind the front one. On the bench there is a
rule that cannot go wrong, whichever way round the drive unit lies:

> One motor's dots up. The other motor's dots one tooth **outwards**.

- It works the same walking backward.
- One tooth inwards is the worst case of the table. The side view in step B6 shows which one you have.
- Front and rear legs on one side never come closer than 46 mm, whatever the tooth (`sim/test_scrub.py`).
- The diagonal legs no longer step at exactly the same moment. That is the point: the next pair is already
  down when the first one lets go.

## Will it walk?

With the middle value of every number, the simulated robot goes **0.14 m in 8 s in step and 1.03 m one tooth
back**, at full stick on a flat floor.

But the motor, the losses and the floor are not measured, and the ranges are wide: a stall torque from 0.03 to
0.12 Nm, for example. So 80 robots that could all be the real one were simulated for each case. "Walks"
means at least 150 mm in 5 s. These are shares of the possibilities, not promises.

| Motors | In step | One tooth back |
| --- | --- | --- |
| yellow TT, 1:48 | 22 % | 34 % |
| yellow TT, 1:120 (same body, slower, stronger) | 62 % | 75 % |

The wobble gets smaller too: the largest tilt falls from about 12 to 8 degrees.

The stall torque of the motor matters most, and it takes ten minutes to measure. Push a 50 mm lever
on the motor shaft against a kitchen scale, 6 V on the motor, one second at a time:

| The scale reads | Walks, one tooth back |
| --- | --- |
| 160 g (the quoted 0.078 Nm) | 45 % |
| 220 g | 65 % |
| 300 g | 80 % |
| 400 g, a 1:120 motor at 80 rpm | 88 % |
| 550 g, a 1:120 motor at 80 rpm | 95 % |

## On the bench

[`docs/bench`](../bench/README.md): the lever and the scale before anything is built, then one tooth back
against in step, on the same floor.
