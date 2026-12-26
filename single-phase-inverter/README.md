# Single-Phase MOSFET Inverter
Part of the ELC (Experiential Learning Centre) activity, Semester V, TIET Patiala. See the [main README](../README.md) and the [report](../report/ELC_Project_Report.pdf).

A half-bridge inverter leg built around the IR2104 gate driver and driven by sine PWM from an Arduino Uno. The board has three identical leg modules: one gives a half bridge, two a full bridge and three a three-phase inverter.

![Simulated inverter waveforms](images/02_inverter_waveforms.png)

## Contents
| Folder | What is inside |
|---|---|
| `hardware/schematics/` | Redrawn circuit diagrams; `draw.py` regenerates them (`pip install schemdraw matplotlib numpy`) |
| `arduino/spwm_inverter/` | 50 Hz SPWM sketch, 10 kHz carrier on pins D9 and D10 |
| `matlab/` | `run_inverter_simulation.m` builds and runs the Simulink model; outputs in `matlab/results/` |
| `images/` | Board photos, test set-up, oscilloscope readings, simulation images |

## Design
| Item | Value |
|---|---|
| DC bus / driver supply | 50 V / 15 V (7815 regulator) |
| MOSFETs | IRF740 (component list); IRFZ44N devices appear in the board photographs |
| Gate resistors | 10 Ω |
| Bootstrap | 0.47 µF with 1N4007 (UF4007 recommended at higher frequency) |
| Modulation | m = 0.8, 50 Hz reference, 10 kHz carrier |

## Results
Simulation (MATLAB R2026b, ideal switches, load 10 Ω + 20 mH):
- Output fundamental: 20.00 V peak (calculated 20.00 V)
- Output total RMS: 25.00 V
- Load current fundamental: 1.693 A peak (calculated 1.69 A)
- Load current THD: 1.08 %

Bench: gate PWM frequency measured on the oscilloscope as 9.53 kHz (10 kHz set in the sketch). The photographs show the fabricated leg boards and the test set-up.

## Run the simulation
Open `matlab/` in MATLAB with Simulink and run `run_inverter_simulation`.

## Datasheets
[IR2104](https://www.infineon.com/api/redirect/ispn/IR2104S) · [IRF740](https://www.vishay.com/docs/91054/91054.pdf)
