# Wafer Yield Analysis Report

## Executive summary

This synthetic study analyzed **360 production wafers** across three
chambers. Mean yield was **96.79%**. The Pareto analysis
identified **Particle** and
**Electrical** as the two largest defect categories,
together representing **55.9%** of recorded defects.

The observational evidence points to particle loading, alignment deviation, and
etch-time deviation as the leading yield-loss signals. Chamber **C**
had the lowest mean yield. A separate balanced 2x2 experiment found a
**-1.24 percentage-point temperature-by-pressure effect**,
indicating that the high-temperature/high-pressure combination should be
avoided while a confirmation run is completed.

## Data and method

- Production data: synthetic wafer-level process readings, defect counts, and
  calculated die yield.
- Failure classification: each wafer is labelled by its highest-count defect
  family.
- Variation: a 3-sigma screening chart and chamber box plots.
- Association: Pearson correlations using absolute deviations from nominal
  settings where the simulated response is non-linear.
- DOE: balanced randomized 2x2 comparison at 395/405 °C and 48/52 mTorr with
  12 replicates per treatment.

The 3-sigma plot is a screening visualization rather than a formal SPC control
chart because the synthetic observations are individual wafers and rational
subgroups were not defined. It flagged **2** wafers.

## Defect Pareto

| defect_type   |   count |   percentage |   cumulative_percentage |
|:--------------|--------:|-------------:|------------------------:|
| Particle      |    4034 |        34.89 |                   34.89 |
| Electrical    |    2432 |        21.03 |                   55.92 |
| Overlay       |    2418 |        20.91 |                   76.84 |
| Etch          |    2025 |        17.51 |                   94.35 |
| Crack         |     653 |         5.65 |                  100    |

![Defect Pareto](figures/01_defect_pareto.png)

## Process variation

| chamber   |   mean |   std |   count |
|:----------|-------:|------:|--------:|
| A         | 96.843 | 0.837 |     138 |
| B         | 96.993 | 0.753 |     132 |
| C         | 96.404 | 0.838 |      90 |

![Yield control chart](figures/02_yield_control_chart.png)

![Chamber variation](figures/03_chamber_variation.png)

Chamber comparisons are observational: chamber assignment was not randomized,
so recipe mix, maintenance state, or incoming material may confound the result.

## Process parameters and yield

|                          |   correlation |
|:-------------------------|--------------:|
| alignment_deviation_um   |        -0.5   |
| particle_count           |        -0.422 |
| pressure_deviation_mtorr |        -0.274 |
| etch_time_deviation_s    |        -0.198 |
| temperature_deviation_c  |        -0.132 |
| gas_flow_deviation_sccm  |        -0.061 |

![Correlation heatmap](figures/04_correlation_heatmap.png)

![Process drivers](figures/05_process_drivers.png)

Correlation is used to prioritize investigation, not to claim causation.
Absolute deviations are included because distance from a process target can
matter even when the raw linear correlation is near zero.

## Root-cause hypotheses

1. **Particle contamination:** particle count is negatively associated with
   yield and particle defects lead the Pareto. Chamber C's simulated particle
   burden makes chamber condition or cleaning effectiveness a testable cause.
2. **Overlay control:** larger absolute alignment offsets increase overlay
   failures. Verify calibration, wafer clamping, and alignment-mark quality.
3. **Etch stability:** departures from nominal etch time and pressure increase
   etch-related failures. Review endpoint control and pressure regulation.
4. **Temperature-pressure interaction:** the controlled comparison indicates
   that the joint setting matters; single-factor tuning would miss this risk.

## DOE-style comparison

Mean yield by treatment:

|   temperature_c |     48 |     52 |
|----------------:|-------:|-------:|
|             395 | 97.498 | 97.934 |
|             405 | 97.206 | 95.168 |

Estimated full low-to-high effects:

| term                   |   estimate |   effect |   effect_se |
|:-----------------------|-----------:|---------:|------------:|
| Intercept              |     96.952 |   96.952 |       0.04  |
| Temperature            |     -0.764 |   -1.529 |       0.081 |
| Pressure               |     -0.4   |   -0.801 |       0.081 |
| Temperature x Pressure |     -0.619 |   -1.238 |       0.081 |

![DOE interaction](figures/06_doe_interaction.png)

The estimated temperature main effect was **-1.53 points**, the
pressure main effect was **-0.80 points**, and their interaction
was **-1.24 points**. These are simulated estimates from a
balanced design; production release would also require engineering limits,
repeatability checks, and confirmation lots.

## Recommended corrective actions

1. **Contain:** temporarily avoid the 405 °C / 52 mTorr combination and increase
   inspection on chamber C output.
2. **Particle reduction:** inspect chamber C, verify post-clean particle counts,
   and use before/after monitor wafers to quantify improvement.
3. **Alignment:** calibrate the alignment system and set a reaction threshold on
   absolute offset before processing product wafers.
4. **Etch controls:** validate endpoint detection and pressure-controller
   stability; trend absolute deviation from target, not only the raw value.
5. **Confirm causality:** repeat the 2x2 experiment across chambers and lots,
   randomize run order, add center points, and block by chamber.
6. **Verify effectiveness:** predefine acceptance criteria (higher mean yield,
   reduced top-two defect counts, and stable within-chamber variation) before
   closing corrective actions.

## Limitations

All values are synthetic and the embedded relationships are simplified.
Pearson correlation captures only linear association, dominant-defect labels
discard secondary failure information, and the DOE studies only two factors at
two levels. The project demonstrates an analysis workflow rather than a
production-ready process disposition.
