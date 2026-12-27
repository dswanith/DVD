# Speaker notes, Phase 2 deck (final version, 27 December 2026)

## Slide 1: Title

Good morning. In Phase 1 we showed what the IDAC and its controller are and how we planned to build them. This is Phase 2: what we actually built, how we checked it, and what the numbers are.

## Slide 2: What Phase 2 Covers

In Phase 1 we planned ten weeks of work. This table is the plan against what is finished. All seven items are done. After the first version missed several targets we redesigned the DAC, and the full DAC now has a layout. The bias resistors and capacitors are not in that layout.

## Slide 3: Changes from Phase 1

Two things changed from the Phase 1 plan. The lab computer has the 90 nanometre kit, not the 45 nanometre one, so everything was redone in 90 nanometres at 1.2 volts. The controller code was given; our work was checking it, fixing one fault in its test mode, and fitting it into the chip flow. The DAC now needs only one 15 microamp reference.

## Slide 4: Idea: A Normal PLL

A normal PLL has one loop. A phase detector compares the reference with the divided oscillator, a charge pump and loop filter make the control voltage, and the oscillator follows. The divider is inside the loop, so the noise of the detector and charge pump is multiplied by the division ratio squared. The sub-sampling PLL on the right removes the divider from the phase loop, which is why it is quieter. That is also why it needs a second loop to start.

## Slide 5: Comparison

This table compares three ways of making a clock. All entries are qualitative and come from the papers we cite; we did not simulate a normal PLL. The last column is our design: the sub-sampling PLL with the frequency loop in front.

## Slide 6: Blocks in the Loop

The loop has two sides. The frequency side measures the oscillator and gives our controller a code. The phase side is the sub-sampling loop and the handover controller. Our block is in the middle: the controller and the current DAC. The numbers that belong to the other teams are left out. The red dashed arrow is the phase input we propose to add.

## Slide 7: Specifications

These are the targets for our block only: the current DAC and its controller. The specifications of the other teams are not listed here. The next slide shows where these numbers come from.

## Slide 8: How We Arrived at the Specs

We did not pick these numbers freely; the loop fixes them. The loop capacitor and the update time with a 60 microamp step give 42 millivolts per step, which moves the oscillator by about 6 megahertz, about 1.4 codes. A gain near 1.4 settles in a few updates, so the step size and its accuracy follow from that. The window and the dead zone come from the supply and from what the phase loop can capture.

## Slide 9: How We Arrived at the Design

Sixty microamps is four fingers of fifteen. The first sizes came from the square-law equation. That version leaked too much and lost current at the slow corner, so we ran five sizing rounds in Spectre. The switches became high-threshold devices, the mirrors became wider or shorter so they need less voltage, and the bias branches became three times stronger.

## Slide 10: The IDAC Controller

The controller is mostly small logic. The important choice is that there is only one register, at the output, so the analog switches are driven straight from flip-flops and nothing glitches. Everything else is control: synchronisers for the signals from the other blocks, a bias power-up count, and a flag if the loop gets stuck.

## Slide 11: Phase Input to the Controller

Frequency and phase are linked: frequency is how fast the phase changes. A frequency error of one code, 4.5 megahertz, moves the sampled phase by 40 degrees every reference period. Today our controller sees only frequency. The phase flag from the detector goes to the handover controller, which then switches our controller on or off. We propose to also give the controller the phase flag directly, so it can restart the correction as soon as the phase drifts out of range. This is a proposal; the Verilog does not have the port yet.

## Slide 12: Controller Behaviour

Left: the size of the error sets how many current cells turn on. Four gain settings are available. We run the system at half gain because it settled fastest in the loop tests. Right: the dead zone. Inside it the output is zero so the loop can hand over without hunting.

## Slide 13: The Current DAC

The DAC is made of identical cells, 1, 2, 4, 8 and 16 of them per bit, in a PMOS half that pushes current and an NMOS half that pulls it. Each cell is a current mirror with a cascode on top that also works as the switch. On the right is one bit from Virtuoso: the pull-down and the drivers on the left, the mirror and switch pairs on the right. The complete DAC has 110 parts and is drawn the same way.

## Slide 14: Accuracy of the Steps

The step is 61 to 64 microamps over the corners, and the steps are almost perfectly even: the worst error is under two hundredths of a step. Source and sink agree within 3 percent. The one 15 microamp reference is ideal in these runs.

## Slide 15: Drift Over VCTRL

The current should not change as VCTRL moves between 0.3 and 0.9 volts. In the first version the slow corner moved 15 percent, above the 10 percent limit. With the new mirrors it moves about 7 percent, and the other corners about 1 percent, so all three now pass.

## Slide 16: Switching and Leakage

High-threshold switches brought the typical leakage from 670 nanoamps to 4, inside the limit. The glitch when all bits change, for example 15 to 16, is about half of what it was, but still above the 4 millivolt target. The stronger bias costs supply current: about 160 microamps against a limit of 150.

## Slide 17: Monte Carlo

We ran 200 random draws of transistor mismatch at the typical corner. The step size spreads by about 4 percent, and the DAC stays monotonic in every run; the worst step error is 0.27 of a step. The reference current is ideal here, so its spread is not included, and the process itself was not varied.

## Slide 18: Verifying the Controller

We checked the controller three ways: a reference calculation on twenty thousand random inputs, a closed loop with a model of the VCO and TDC, and a random test of two hundred thousand cycles in each clocking style. The random test found one real corner case in the test mode. We fixed it with one line and ran the checks again.

## Slide 19: Synthesis and P&R

The controller was turned into gates with Cadence RTL Compiler and placed and routed with Encounter. It meets the 150 megahertz target at the slow corner, with the wiring extracted. An earlier version in OpenROAD with 130 nanometre cells missed 150 megahertz by 1.4 nanoseconds. There is no 90 nanometre cell library on this machine, so we used the 45 nanometre library that comes with Encounter. That means the controller and the 90 nanometre DAC cannot go on one chip as they are.

## Slide 20: Layout, DRC and LVS

This is the layout of the complete DAC, drawn by script and checked with the foundry rules in Assura. It is clean and matches its schematic. The units of each bit are spread evenly around the centre, so a gradient along the row affects every bit alike. The bias resistors and capacitors are not in the layout, and we have not simulated extracted parasitics.

## Slide 21: In the Closed Loop

Finally the new transistor DAC was put in the loop with the oscillator, divider, loop filter and phase detector. All three corners lock at 2.4 gigahertz; the slow corner takes about 3.3 microseconds. With the first bias of the phase detector the slow corner did not lock, because the leakage of the old DAC had been helping it. Raising that bias from 12 to 30 microamps fixed it.

## Slide 22: Results vs Targets

Here is the honest summary; where there are three numbers they are typical, slow and fast. The redesign fixed the slow-corner drift, brought the typical leakage inside its limit and halved the glitch. The controller now meets 150 megahertz. Still open are the glitch and the supply current, which is about 10 microamps too high at the typical corner.

## Slide 23: Conclusion

To wrap up: the DAC and its controller work and lock the loop in all corners. The redesign fixed drift and leakage, and the whole DAC now has a layout. What remains is the switching glitch, a slightly high supply current, and a simulation with layout parasitics.

## Slide 24: References

The sources we used. The first two are the papers behind the loop, and the last is the kit manual for the 90 nm process we used.
