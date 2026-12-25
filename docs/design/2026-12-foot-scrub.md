# POTRO: feet that scrub, and one tooth of chain

**Everything on this page is simulated or calculated. Nothing is measured yet.** It comes from
[olivaw-twin](https://github.com/Project-Olivaw/olivaw-twin), where the whole linkage walks in a
physics engine. Two things to do on the bench decide if it is right; they are at the end.

## What the torque margin leaves out

`sim/report.py` gives a margin of 1.385. It counts one load: lifting the robot's weight 5.3 mm per
radian of crank. That load gives its energy back on the way down, so over a full turn it costs
nothing.

Feet on the floor at the same time do not move back at the same speed. The hull can only follow one
of them, so the others slide under load, and that energy is lost. Over a full turn, with a 902 g
robot on a floor with friction 0.7:

| Chains | Lost to sliding, geometry only | Torque a perfect motor needs, full physics |
| --- | --- | --- |
| one tooth forward (+36 degrees) | 62 mNm | 59 mNm |
| as drawn | 37 mNm | 43 mNm |
| **one tooth back (-36 degrees)** | **8 mNm** | **12 mNm** |
| two teeth back (-72 degrees) | 12 mNm | 15 mNm |

Mean torque on both axles together, turned slowly. The two columns are independent: the first has no
simulator in it. olivaw-twin checks them against each other in `core/tests/test_potro_scrub.py`.

For comparison, two motors at the quoted 0.078 Nm, with the 55 percent duty cap and half lost in the
drivetrain, give about 65 mNm at stall.

## One tooth back

The sprockets have 10 teeth, so one tooth is 36 degrees. Nothing has to be printed again. Walking
forward, the tops of the cranks move to the front. "One tooth back" means the rear axle runs 36
degrees behind the front one:

1. Close both chains as in the manual and turn the cranks by hand.
2. Lift both chains off the rear sprockets.
3. Turn the rear axle 36 degrees against the walking direction. Both rear cranks move together.
4. Put both chains back. Left and right must have moved the same tooth.

Each leg stays inside its own space whatever the phase, so nothing new can collide.

## Will it walk?

The motor, the losses and the floor are not measured, so 80 robots that could all be the real one
were simulated for each case. "Walks" means at least 150 mm in 5 s. These are shares of the
possibilities, not promises.

| Motors | As drawn | One tooth back |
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

1. **Before buying anything: the lever and the scale.** Both motors. Write the grams in
   `hardware/params.toml`.
2. **With the legs on: as drawn, then one tooth back.** Same floor, same battery. Record both with
   `twin record`. If the second is not clearly better, this page is wrong and should say so.
