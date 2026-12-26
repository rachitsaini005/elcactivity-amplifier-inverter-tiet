# ELC Project: Single-Phase Inverter and Class-D Audio Amplifier
**Rachit Saini** · Roll No. 102304007 · Thapar Institute of Engineering & Technology, Patiala
Faculty guide: Dr. Sridhar Joshi (Assistant Professor, DEIE)

This repository holds the work done for the Semester V **ELC (Experiential Learning Centre) activity** of the Department of Electrical and Instrumentation Engineering. It has two projects that share one half-bridge power stage built on the IR2104 gate driver.

| Project | Folder | Summary |
|---|---|---|
| Single-phase MOSFET inverter | [`single-phase-inverter/`](single-phase-inverter/) | IR2104 leg modules, Arduino sine PWM, fabricated boards, scope readings and Simulink model |
| Switch-mode audio amplifier | [`class-D-amplifier/`](class-D-amplifier/) | 200 kHz PWM amplifier for a 4 Ω speaker: design, redrawn circuits and Simulink model |

The full report, covering theory, calculations, circuits, simulation and testing, is in [`report/`](report/) as a [PDF](report/ELC_Project_Report.pdf).

## Repository layout
```
elcactivity-amplifier-inverter-tiet/
├── README.md
├── report/                      project report (.pdf)
├── single-phase-inverter/
│   ├── hardware/schematics/     redrawn circuit diagrams + draw.py
│   ├── arduino/spwm_inverter/   SPWM sketch
│   ├── matlab/                  Simulink script + results
│   └── images/                  photos, scope readings, simulation images
└── class-D-amplifier/
    ├── hardware/schematics/     redrawn circuit diagrams + draw.py
    ├── matlab/                  Simulink script + results
    └── images/                  simulation images
```

## Headline results
| | Calculated | Simulated |
|---|---|---|
| Inverter output fundamental (m = 0.8, 50 V bus) | 20.00 V peak | 20.00 V peak |
| Inverter load current (10 Ω + 20 mH) | 1.69 A peak | 1.693 A peak, 1.08 % THD |
| Amplifier output at 1 kHz into 4 Ω | 20 V peak, 50 W | 20.03 V peak, 50.1 W |
| Amplifier voltage gain | 50 | 50.1 |

The inverter's gate PWM frequency was measured on the bench as 9.53 kHz (10 kHz set).

## Requirements
- MATLAB with Simulink (scripts run in R2026b), no extra toolboxes
- Python 3 with `schemdraw`, `matplotlib`, `numpy` to regenerate schematics
- Arduino IDE for the inverter sketch

## License
The code in this repository (MATLAB scripts, Arduino sketch and schematic-generation script) is released under the [MIT License](LICENSE). Copyright (c) 2025 Rachit Saini.

The report, schematics and images are shared for academic reference. Please credit the author if you reuse them.

This work was carried out as an ELC (Experiential Learning Centre) activity at the Department of Electrical and Instrumentation Engineering, Thapar Institute of Engineering & Technology, Patiala. Third-party datasheets are linked, not redistributed, and remain the property of their manufacturers.
