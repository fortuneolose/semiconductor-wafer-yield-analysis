# Semiconductor Wafer Yield Analysis

An end-to-end, reproducible Python case study that applies process-engineering
methods to a synthetic semiconductor wafer-production dataset. The project
turns wafer-level process and defect data into an investigation plan using
yield monitoring, Pareto prioritisation, chamber stratification, parameter
screening, and a randomized 2x2 design of experiments (DOE).

> **Portfolio context:** This is an independent learning project created to
> demonstrate skills relevant to a potential Process Engineer role at Intel.
> It is not affiliated with or endorsed by Intel, contains no Intel data, and
> must not be interpreted as a model of any Intel manufacturing process.

<p align="center">
  <img src="docs/images/linkedin_01_project_summary_card.png"
       alt="Project summary showing 360 wafers, 96.79 percent mean yield, 55.9 percent top-two defect share, and a 2x2 DOE"
       width="850">
</p>

## Project objective

The case study answers the practical questions a process engineer faces when
yield performance needs investigation:

1. Which defect families account for most of the loss?
2. Is the process showing unusual wafer-to-wafer variation?
3. Does performance differ by process chamber?
4. Which measured parameters should be investigated first?
5. Which suspected relationships are merely observational, and which can be
   tested under controlled conditions?
6. What containment, confirmation, and control actions follow from the data?

The workflow deliberately separates **signal detection** from **causal
confirmation**. Production correlations create testable hypotheses; a
randomized factorial experiment is used to estimate controlled effects.

## Executive results

| Measure | Result | Engineering interpretation |
|---|---:|---|
| Production wafers | 360 | Enough observations to demonstrate stratification and screening |
| Mean simulated yield | 96.79% | Baseline for comparison and monitoring |
| Largest defect family | Particle, 34.89% | First defect-reduction investigation priority |
| Top-two defect share | 55.92% | Particle and electrical defects dominate the Pareto |
| Lowest-yield chamber | Chamber C, 96.40% | Investigation signal, not proof of chamber causality |
| Wafers beyond the 3-sigma screen | 2 | Candidates for excursion review |
| Strongest screened yield association | Alignment deviation, r = -0.50 | Calibration and alignment control are testable hypotheses |
| Temperature main effect | -1.53 percentage points | Higher tested temperature reduced yield in the simulated DOE |
| Pressure main effect | -0.80 percentage points | Higher tested pressure reduced yield in the simulated DOE |
| Temperature-pressure interaction | -1.24 percentage points | The joint high/high setting performed worse than additive effects imply |

All results are generated from synthetic data with intentionally embedded
signals. They show whether the analysis recovers known ground truth; they are
not production recommendations.

## Engineering workflow

```text
Synthetic wafer data
        |
        v
Data validation and feature engineering
        |
        +--> Defect Pareto --------> prioritise failure modes
        |
        +--> Run-order screen -----> identify unusual wafers
        |
        +--> Chamber stratification -> localise process variation
        |
        +--> Correlation screening -> form root-cause hypotheses
        |
        +--> Randomized 2x2 DOE ---> estimate main and interaction effects
        |
        v
Contain -> diagnose -> confirm -> implement -> sustain
```

### 1. Defect prioritisation

The analysis aggregates five defect families and builds a Pareto chart. Particle
and electrical defects account for 55.92% of the simulated defect population,
converting a broad failure list into a focused improvement queue. Pareto rank is
used alongside engineering severity; frequency alone should not determine risk.

<p align="center">
  <img src="docs/images/extracted_01_defect_pareto.png"
       alt="Pareto chart of particle, electrical, overlay, etch, and crack defects"
       width="780">
</p>

### 2. Variation and chamber screening

Yield is viewed in run order against mean and 3-sigma screening limits, then
stratified by chamber. Two wafers fall beyond the screening limits, while
Chamber C has the lowest average yield.

<p align="center">
  <img src="docs/images/extracted_02_yield_by_run_order.png"
       alt="Simulated wafer yield plotted by run order with mean and 3-sigma screening limits"
       width="780">
</p>

<p align="center">
  <img src="docs/images/extracted_03_chamber_variation.png"
       alt="Box plots comparing simulated yield distributions for chambers A, B, and C"
       width="680">
</p>

This chart is intentionally described as a **3-sigma screen**, not a formal SPC
control chart. Individual wafers were simulated without rational subgroups or a
demonstrated stable baseline. In a production setting, chart selection and
limits would depend on the sampling plan, process distribution, autocorrelation,
measurement system, and control strategy.

### 3. Process-parameter screening

Pearson correlation is applied to physically meaningful deviations from nominal
settings. Absolute deviation is useful here because being far from target can
matter even when positive and negative offsets cancel in a raw linear
correlation.

<p align="center">
  <img src="docs/images/extracted_04_correlation_heatmap.png"
       alt="Correlation heatmap for process-parameter deviations, particles, and wafer yield"
       width="780">
</p>

The leading simulated yield-loss signals are:

- alignment deviation: **-0.50**;
- particle count: **-0.42**;
- pressure deviation: **-0.27**;
- etch-time deviation: **-0.20**.

These values rank investigation priorities; they do not establish causation.
Potential confounders include chamber state, recipe mix, incoming material,
maintenance history, metrology behaviour, and run sequence.

### 4. Controlled DOE comparison

A separate balanced, randomized 2x2 experiment compares:

- temperature at 395 degrees C and 405 degrees C;
- pressure at 48 mTorr and 52 mTorr;
- 12 replicates per treatment combination.

The coded-factor least-squares model estimates temperature, pressure, and their
interaction. The non-parallel response lines show why one-factor-at-a-time
tuning could miss the high-temperature/high-pressure penalty.

<p align="center">
  <img src="docs/images/extracted_06_doe_interaction.png"
       alt="DOE interaction plot comparing yield by temperature at two pressure levels"
       width="720">
</p>

A production confirmation would add engineering limits, center points,
repeatability checks, chamber or lot blocking, and predefined acceptance
criteria before changing a process window.

### 5. Corrective-action logic

The analysis ends with a decision path rather than a chart:

<p align="center">
  <img src="docs/images/linkedin_06_corrective_action_plan_card.png"
       alt="Corrective-action plan covering containment, diagnosis, confirmation, implementation, and sustainment"
       width="850">
</p>

1. **Contain:** avoid the simulated 405 degrees C / 52 mTorr combination while
   increasing review of Chamber C output.
2. **Diagnose:** inspect particle loading, alignment calibration, pressure
   stability, and etch endpoint control.
3. **Confirm:** repeat a blocked and randomized experiment across chambers and
   lots, including center points.
4. **Implement:** define reaction limits, update the process window, and
   document the control plan.
5. **Sustain:** trend yield and defect rates and audit recurrence, false alarms,
   and corrective-action effectiveness.

## Skills demonstrated

| Skill area | Evidence in this repository | Relevance to a Process Engineer role |
|---|---|---|
| Yield analysis | Wafer-level yield calculation, run-order visualization, defect summaries | Quantifies loss and identifies where engineering attention has the highest return |
| Defect Pareto analysis | Ranked defect counts and cumulative contribution | Converts many failure modes into a defensible improvement priority |
| Process variation | 3-sigma screening and chamber-level distribution comparison | Supports excursion detection, equipment matching, and systematic stratification |
| Statistical discipline | Explicit separation of association, screening, and causality | Prevents process decisions from being overstated or based on correlation alone |
| Root-cause analysis | Hypotheses tied to particles, alignment, etch stability, and chamber condition | Turns statistical signals into physical checks and testable mechanisms |
| DOE | Balanced randomized 2x2 design with main and interaction effects | Tests process-window changes efficiently and exposes interactions missed by one-factor tuning |
| Data engineering | Deterministic synthetic-data generation and structured CSV outputs | Makes analyses repeatable, auditable, and easier to review |
| Python analytics | NumPy, pandas, and Matplotlib workflow | Automates recurring engineering analysis and reporting |
| Corrective-action planning | Contain-diagnose-confirm-implement-sustain sequence | Connects investigation results to manufacturing decisions and verification |
| Technical communication | Automated Markdown report, figures, technical brief, and portfolio visuals | Communicates evidence, assumptions, risks, and next actions across teams |

## Relevance to a potential Intel Process Engineer role

Semiconductor Process Engineers need to connect physical process behaviour,
equipment state, metrology, defect signatures, and statistical evidence. This
project demonstrates that reasoning pattern in five ways:

### Manufacturing and yield ownership

The analysis begins with yield and defect impact rather than isolated model
accuracy. It prioritises loss, stratifies it by equipment, and proposes
verification metrics. This is directly relevant to sustaining a process,
responding to excursions, and improving manufacturing performance.

### Equipment and chamber thinking

Chamber C is treated as a localisation clue. The proposed follow-up checks
cleaning effectiveness, particle burden, calibration, pressure regulation, and
endpoint behaviour while acknowledging recipe and material confounding. That is
the correct level of caution before attributing a yield gap to hardware.

### Process-window development

The DOE section estimates both main effects and an interaction. This supports
process-window reasoning: settings cannot always be optimized independently,
and a joint condition may create risk even when each factor appears acceptable
on its own.

### Structured problem solving

The project progresses from detection to prioritisation, hypothesis formation,
controlled confirmation, corrective action, and sustainment. The sequence is
compatible with common continuous-improvement and excursion-response methods
without claiming that a simulated study replaces factory procedures.

### Cross-functional communication

The code produces data tables, engineering plots, and a plain-language report.
The repository also includes a technical brief and presentation-ready images.
This demonstrates the ability to adapt one body of evidence for engineers,
manufacturing partners, and decision-makers.

## Technical implementation

### Stack

- Python 3.10 or later
- NumPy for deterministic simulation and least-squares estimation
- pandas for wafer-level transformation, grouping, and CSV output
- Matplotlib for engineering visualizations

### Reproducibility

- Fixed random seeds make every run repeatable.
- Production observations and DOE observations are generated separately.
- The analysis script rebuilds all CSV files, figures, and the Markdown report.
- Output files are versioned so results can be inspected without executing code.

### Repository structure

```text
.
|-- analysis.py                         # data generation, analysis, plots, report
|-- create_word_report.py               # formatted technical-report generator
|-- requirements.txt                    # Python dependencies
|-- outputs/
|   |-- data/                           # production, Pareto, correlation, DOE CSVs
|   |-- figures/                        # generated analysis figures
|   `-- report.md                       # generated detailed findings
|-- docs/
|   `-- images/                         # portfolio and extracted project visuals
|-- Simulated_Wafer_Yield_Analysis_Intel_PIE.docx
|-- Wafer_Yield_Analysis_Technical_Brief_for_Intel_Teams.docx
`-- Wafer_Yield_Analysis_Technical_Brief_for_Intel_Teams.pdf
```

## Run the analysis

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python analysis.py
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python analysis.py
```

Generated artifacts are written to:

- `outputs/data` for CSV results;
- `outputs/figures` for plots;
- `outputs/report.md` for the complete analysis report.

## Suggested production extensions

This case study could be raised toward a production-grade workflow by adding:

- measurement-system analysis and gauge repeatability/reproducibility;
- formal SPC chart selection using rational subgroups and validated baselines;
- lot, route, product, tool, chamber, operator, and maintenance stratification;
- wafer-map spatial signatures and defect-coordinate clustering;
- process capability metrics tied to engineering specification limits;
- mixed-effects or hierarchical models for tool, lot, and wafer nesting;
- multiple-comparison control and confidence intervals;
- DOE center points, blocking, randomization checks, and confirmation lots;
- automated data-quality checks, provenance, tests, and pipeline monitoring;
- economic prioritisation using scrap, rework, cycle-time, and reliability risk.

## Limitations

- Every observation is synthetic and the causal signals are intentionally
  embedded.
- Pearson correlation measures linear association and is sensitive to the
  selected feature representation.
- Dominant-defect labels simplify wafers that may contain multiple meaningful
  failure mechanisms.
- The 2x2 DOE studies only two factors at two levels and cannot estimate process
  curvature.
- No claim is made about actual Intel tools, recipes, process windows, control
  limits, defect mechanisms, or manufacturing performance.

The repository demonstrates an engineering analysis workflow and the judgment
to state what the evidence can—and cannot—support.
