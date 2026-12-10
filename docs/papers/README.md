# Related papers and projects

A reading list for taking this robot further. Every link was opened when the entry was added.
**Read first** marks the three to start with.

## Why these link lengths, and can they be improved?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| **Read first** | Daniel Giesbrecht. *Design and Optimization of a One-Degree-of-Freedom Eight-Bar Leg Mechanism for a Walking Machine.* Master's thesis, University of Manitoba, 2010. [link](https://mspace.lib.umanitoba.ca/handle/1993/3922) | A full kinematic and force analysis of the Jansen eight-bar leg, with an optimisation of its link lengths against stated objectives; the method to apply to the 63 mm step and 22.5 mm lift reported by `sim/report.py`. |
| **Read first** | Amanda Ghassaei. *The Design and Optimization of a Crank-Based Leg Mechanism.* Senior thesis, Pomona College, 2011. [link](https://www.amandaghassaei.com/files/thesis.pdf) | A worked example of defining a foot-path quality measure and searching link lengths for it, written at the level of this repo's `linkage.py`. |
| | Kazuma Komoda, Hiroaki Wagatsuma. *Energy-Efficacy Comparisons and Multibody Dynamics Analyses of Legged Robots with Different Closed-Loop Mechanisms.* Multibody System Dynamics, 2016. [link](https://doi.org/10.1007/s11044-016-9532-9) | A comparison of the Chebyshev, Klann and Jansen legs on the same terms, to judge whether another linkage would suit two TT motors better. |
| | Joseph C. Klann. *Walking Device.* US Patent 6,260,862, 2001. [link](https://patents.google.com/patent/US6260862B1/en) | The main alternative single-crank leg, with fewer links per leg and a higher step. |

## How much torque does the walker need, and how does it move under load?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| **Read first** | Shunsuke Nansai, Mohan Rajesh Elara, Masami Iwase. *Dynamic Analysis and Modeling of Jansen Mechanism.* Procedia Engineering, 2013. [link](https://doi.org/10.1016/j.proeng.2013.09.238) | Equations of motion for the Jansen leg, the step beyond the static torque estimate behind the 1.52 margin in the CAD report. |
| | Lalit Patnaik, Loganathan Umanand. *Kinematics and Dynamics of Jansen Leg Mechanism: A Bond Graph Approach.* Simulation Modelling Practice and Theory, 2016. [link](https://doi.org/10.1016/j.simpat.2015.10.003) | A second, independent dynamic model, useful for cross-checking crank torque over one turn. |
| | Shunsuke Nansai, Rajesh Elara Mohan, Ning Tan, Nicolas Rojas, Masami Iwase. *Dynamic Modeling and Nonlinear Position Control of a Quadruped Robot with Theo Jansen Linkage Mechanisms and a Single Actuator.* Journal of Robotics, 2015. [link](https://doi.org/10.1155/2015/315673) | A four-leg Jansen walker modelled as one mechanism driven by one actuator, which is what the two chained motors of this build amount to. |
| | V. Vujošević, M. Mumović, A. Tomović, R. Tomović. *Robot Based on Walking Jansen Mechanism.* IOP Conference Series: Materials Science and Engineering, 2018. [link](https://doi.org/10.1088/1757-899X/393/1/012109) | A small built Jansen robot written up with its design choices, to compare with this one before printing. |

## How could a Jansen walker steer or change its gait?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| | Shunsuke Nansai, Nicolas Rojas, Mohan Rajesh Elara, Ricardo Sosa, Masami Iwase. *On a Jansen Leg with Multiple Gait Patterns for Reconfigurable Walking Platforms.* Advances in Mechanical Engineering, 2015. [link](https://doi.org/10.1177/1687814015573824) | Changing link lengths changes the foot path into several useful gaits; one adjustable link per side is a candidate for version 2 steering. |

## How are linkages designed by computer from a desired motion?

| | Paper | What to take from it for this robot |
| --- | --- | --- |
| | Stelian Coros, Bernhard Thomaszewski, Gioacchino Noris, Shinjiro Sueda, Moira Forberg, Robert W. Sumner, Wojciech Matusik, Bernd Bickel. *Computational Design of Mechanical Characters.* ACM Transactions on Graphics (SIGGRAPH), 2013. [link](https://doi.org/10.1145/2461912.2461953) | Starting from the curve a point should trace and solving for the mechanism, the inverse of what `sim/` does today. |
| | Bernhard Thomaszewski, Stelian Coros, Damien Gauge, Vittorio Megaro, Eitan Grinspun, Markus Gross. *Computational Design of Linkage-Based Characters.* ACM Transactions on Graphics (SIGGRAPH), 2014. [link](https://doi.org/10.1145/2601097.2601143) | Replacing motors with linkages while keeping a motion, the same trade this walker makes with one degree of freedom per side. |

## Open-source projects and datasets

| Project | What to read in it |
| --- | --- |
| [Strandbeest](https://www.strandbeest.com/) | Theo Jansen's own site: the origin of the linkage and of the proportions used in `hardware/params.toml`. |
| [pylinkage](https://github.com/HugoFara/pylinkage) | A Python library for simulating and optimising planar linkages, with particle swarm and differential evolution; a way to run an optimisation without writing the solver. |
| [DIY Walkers](https://www.diywalkers.com/) and its [Strider linkage plans](https://www.diywalkers.com/strider-linkage-plans.html) | Builders' comparisons of Jansen, Klann, Strider and other legs, with practical notes on friction, foot scuffing and turning. |

## Where this could go next

- **Optimise the leg for this robot.** Define the objective as Giesbrecht and Ghassaei do (flat support phase, step height, low peak torque) and search link lengths with pylinkage, keeping `test_linkage.py` as the check.
- **Replace the torque estimate with a dynamic model.** Use Nansai et al. (2013) or Patnaik and Umanand to compute crank torque over a turn, then compare with a measured TT motor.
- **Steering for version 2.** Test differential crank speed against a reconfigurable link as in Nansai et al. (2015), with the DIY Walkers notes on turning as a guide.
- **Try another leg.** Komoda and Wagatsuma, and the Klann patent, give the data to decide whether a different linkage fits the same chassis.
