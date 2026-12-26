# Switch-Mode (Class-D) Audio Power Amplifier
Part of the ELC (Experiential Learning Centre) activity, Semester V, TIET Patiala. See the [main README](../README.md) and the [report](../report/ELC_Project_Report.pdf).

Audio input → TL082 buffer and ×5 gain → 555 carrier (200 kHz) → LM319 PWM comparator with hysteresis → IR2104 half bridge on 50 V → LC low-pass filter → coupling capacitor → 4 Ω speaker.

![Amplifier block diagram](hardware/schematics/00_amp_block.png)

## Contents
| Folder | What is inside |
|---|---|
| `hardware/schematics/` | Redrawn circuits; `draw.py` regenerates them (`pip install schemdraw matplotlib numpy`) |
| `matlab/` | `run_amplifier_simulation.m` builds and runs the Simulink model; outputs in `matlab/results/` |
| `images/` | Simulation images |

## Design
| Item | Value |
|---|---|
| Carrier | 555, R1 10 kΩ, R2 ≈ 310 Ω (220 Ω + 200 Ω trimmer), C1 10 nF, AC-coupled to ±2.5 V |
| Pre-amp gain | 5 (Ra 10 kΩ, Rb 39 kΩ + 1 kΩ) |
| Hysteresis | rc2 1 kΩ, rc4 1 kΩ, rc3 150 kΩ (98.7 mV) |
| Power stage | IR2104, IRF540N, UF4007, 100 µF / 100 V bus capacitor |
| Output filter | 22 µH, 2.2 µF; coupling 2200 µF / 50 V (18 Hz corner into 4 Ω) |
| Rating | 50 W into 4 Ω with one half bridge; 100 W needs a full bridge |

## Results
Simulation (MATLAB R2026b, ideal switches, 1 kHz, 0.4 V peak input, 4 Ω):
- Speaker voltage: 20.03 V peak (calculated 20.0 V)
- Output power: 50.1 W (calculated 50 W)
- Voltage gain: 50.1 (calculated 50)
- Carrier period: 5 µs (200 kHz)
- Filter response: about +2.7 dB peak near 20 kHz for 4 Ω, −2.6 dB at 20 Hz

## Run the simulation
Open `matlab/` in MATLAB with Simulink and run `run_amplifier_simulation`.

## Datasheets
[IR2104](https://www.infineon.com/api/redirect/ispn/IR2104S) · [IRF740](https://www.vishay.com/docs/91054/91054.pdf) · [LM319](https://www.ti.com/lit/ds/symlink/lm319-n.pdf) · [TL082](https://www.st.com/resource/en/datasheet/tl082.pdf) · [LM555](https://www.ti.com/lit/ds/symlink/lm555.pdf)
