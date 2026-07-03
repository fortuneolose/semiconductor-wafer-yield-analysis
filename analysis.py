"""Reproducible synthetic wafer-yield analysis.

Run:
    python analysis.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


SEED = 42
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "data"
FIG_DIR = ROOT / "outputs" / "figures"
REPORT_PATH = ROOT / "outputs" / "report.md"
DEFECT_COLUMNS = [
    "particle_defects",
    "overlay_defects",
    "etch_defects",
    "electrical_defects",
    "crack_defects",
]
COLORS = {
    "blue": "#2166AC",
    "orange": "#E08214",
    "red": "#B2182B",
    "green": "#1B7837",
    "grey": "#6B7280",
}


def make_directories() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)


def generate_production_data(n_wafers: int = 360) -> pd.DataFrame:
    """Create realistic wafer-level observations with embedded process signals."""
    rng = np.random.default_rng(SEED)
    wafer_number = np.arange(1, n_wafers + 1)
    lot_number = (wafer_number - 1) // 12 + 1
    chamber = rng.choice(["A", "B", "C"], n_wafers, p=[0.38, 0.37, 0.25])
    recipe = rng.choice(["R1", "R2"], n_wafers, p=[0.62, 0.38])

    temperature_c = rng.normal(400, 2.7, n_wafers)
    pressure_mtorr = rng.normal(50, 2.0, n_wafers)
    gas_flow_sccm = rng.normal(100, 3.2, n_wafers)
    etch_time_s = rng.normal(60, 1.5, n_wafers)
    alignment_offset_um = rng.normal(0, 0.16, n_wafers)
    particle_count = rng.poisson(
        15
        + np.where(chamber == "C", 8, 0)
        + np.where(lot_number >= 23, 4, 0)
    )
    tested_dies = rng.integers(920, 1081, n_wafers)

    temp_dev = np.abs(temperature_c - 400)
    pressure_dev = np.abs(pressure_mtorr - 50)
    gas_dev = np.abs(gas_flow_sccm - 100)
    etch_dev = np.abs(etch_time_s - 60)
    align_dev = np.abs(alignment_offset_um)
    high_temp_pressure = np.clip(temperature_c - 402, 0, None) * np.clip(
        pressure_mtorr - 51, 0, None
    )

    particle_defects = rng.poisson(
        3.0 + 0.43 * particle_count + np.where(chamber == "C", 2.0, 0)
    )
    overlay_defects = rng.poisson(2.0 + 35.0 * align_dev)
    etch_defects = rng.poisson(
        2.0 + 1.8 * etch_dev + 0.9 * pressure_dev + 0.45 * high_temp_pressure
    )
    electrical_defects = rng.poisson(
        2.5 + 1.2 * temp_dev + 0.45 * gas_dev + np.where(recipe == "R2", 1.4, 0)
    )
    crack_defects = rng.poisson(
        1.0 + 0.42 * pressure_dev + np.where(chamber == "C", 0.8, 0)
    )

    df = pd.DataFrame(
        {
            "wafer_id": [f"W{i:04d}" for i in wafer_number],
            "lot_id": [f"L{i:03d}" for i in lot_number],
            "run_order": wafer_number,
            "chamber": chamber,
            "recipe": recipe,
            "temperature_c": temperature_c,
            "pressure_mtorr": pressure_mtorr,
            "gas_flow_sccm": gas_flow_sccm,
            "etch_time_s": etch_time_s,
            "alignment_offset_um": alignment_offset_um,
            "particle_count": particle_count,
            "tested_dies": tested_dies,
            "particle_defects": particle_defects,
            "overlay_defects": overlay_defects,
            "etch_defects": etch_defects,
            "electrical_defects": electrical_defects,
            "crack_defects": crack_defects,
        }
    )
    df["total_defects"] = df[DEFECT_COLUMNS].sum(axis=1)
    df["good_dies"] = (df["tested_dies"] - df["total_defects"]).clip(lower=0)
    df["yield_pct"] = 100 * df["good_dies"] / df["tested_dies"]
    df["dominant_defect"] = (
        df[DEFECT_COLUMNS]
        .idxmax(axis=1)
        .str.replace("_defects", "", regex=False)
        .str.title()
    )

    # Engineered deviations expose non-linear relationships during screening.
    df["temperature_deviation_c"] = np.abs(df["temperature_c"] - 400)
    df["pressure_deviation_mtorr"] = np.abs(df["pressure_mtorr"] - 50)
    df["gas_flow_deviation_sccm"] = np.abs(df["gas_flow_sccm"] - 100)
    df["etch_time_deviation_s"] = np.abs(df["etch_time_s"] - 60)
    df["alignment_deviation_um"] = np.abs(df["alignment_offset_um"])
    return df


def generate_doe_data(replicates: int = 12) -> pd.DataFrame:
    """Generate a balanced randomized 2x2 temperature-pressure experiment."""
    rng = np.random.default_rng(SEED + 1)
    rows = []
    for temp_code, temperature in [(-1, 395), (1, 405)]:
        for pressure_code, pressure in [(-1, 48), (1, 52)]:
            for replicate in range(1, replicates + 1):
                # Known interaction: high temperature combined with high pressure
                # is materially worse than either factor alone.
                yield_pct = (
                    97.0
                    - 0.75 * temp_code
                    - 0.40 * pressure_code
                    - 0.65 * temp_code * pressure_code
                    + rng.normal(0, 0.28)
                )
                rows.append(
                    {
                        "temperature_c": temperature,
                        "pressure_mtorr": pressure,
                        "temp_code": temp_code,
                        "pressure_code": pressure_code,
                        "replicate": replicate,
                        "yield_pct": yield_pct,
                    }
                )
    doe = pd.DataFrame(rows).sample(frac=1, random_state=SEED).reset_index(drop=True)
    doe.insert(0, "run_order", np.arange(1, len(doe) + 1))
    return doe


def defect_summary(df: pd.DataFrame) -> pd.DataFrame:
    labels = [column.replace("_defects", "").title() for column in DEFECT_COLUMNS]
    summary = pd.DataFrame(
        {"defect_type": labels, "count": df[DEFECT_COLUMNS].sum().to_numpy()}
    ).sort_values("count", ascending=False)
    summary["percentage"] = 100 * summary["count"] / summary["count"].sum()
    summary["cumulative_percentage"] = summary["percentage"].cumsum()
    return summary.reset_index(drop=True)


def correlation_summary(df: pd.DataFrame) -> pd.DataFrame:
    factors = [
        "temperature_deviation_c",
        "pressure_deviation_mtorr",
        "gas_flow_deviation_sccm",
        "etch_time_deviation_s",
        "alignment_deviation_um",
        "particle_count",
        "yield_pct",
    ]
    return df[factors].corr()


def doe_effects(doe: pd.DataFrame) -> pd.DataFrame:
    """Estimate coded-factor OLS coefficients and convert them to full effects."""
    x = np.column_stack(
        [
            np.ones(len(doe)),
            doe["temp_code"],
            doe["pressure_code"],
            doe["temp_code"] * doe["pressure_code"],
        ]
    )
    y = doe["yield_pct"].to_numpy()
    coefficients, _, _, _ = np.linalg.lstsq(x, y, rcond=None)
    residuals = y - x @ coefficients
    residual_variance = np.sum(residuals**2) / (len(y) - x.shape[1])
    standard_errors = np.sqrt(np.diag(residual_variance * np.linalg.inv(x.T @ x)))
    names = ["Intercept", "Temperature", "Pressure", "Temperature x Pressure"]
    effects = np.where(np.arange(4) == 0, coefficients, 2 * coefficients)
    effect_se = np.where(np.arange(4) == 0, standard_errors, 2 * standard_errors)
    return pd.DataFrame(
        {
            "term": names,
            "estimate": coefficients,
            "effect": effects,
            "effect_se": effect_se,
        }
    )


def save_pareto(summary: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.bar(summary["defect_type"], summary["count"], color=COLORS["blue"])
    ax.set_ylabel("Defect count")
    ax.set_title("Defect Pareto")
    ax.grid(axis="y", alpha=0.25)
    ax2 = ax.twinx()
    ax2.plot(
        summary["defect_type"],
        summary["cumulative_percentage"],
        color=COLORS["orange"],
        marker="o",
        linewidth=2,
    )
    ax2.axhline(80, color=COLORS["red"], linestyle="--", linewidth=1)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Cumulative percentage (%)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "01_defect_pareto.png", dpi=160)
    plt.close(fig)


def save_control_chart(df: pd.DataFrame) -> None:
    mean_yield = df["yield_pct"].mean()
    sigma = df["yield_pct"].std(ddof=1)
    ucl = mean_yield + 3 * sigma
    lcl = mean_yield - 3 * sigma
    outlier = (df["yield_pct"] > ucl) | (df["yield_pct"] < lcl)

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(df["run_order"], df["yield_pct"], color=COLORS["blue"], linewidth=0.8)
    ax.scatter(
        df.loc[outlier, "run_order"],
        df.loc[outlier, "yield_pct"],
        color=COLORS["red"],
        label="Beyond 3 sigma",
        zorder=3,
    )
    ax.axhline(mean_yield, color=COLORS["green"], label="Mean")
    ax.axhline(ucl, color=COLORS["red"], linestyle="--", label="3-sigma limits")
    ax.axhline(lcl, color=COLORS["red"], linestyle="--")
    ax.set(title="Wafer Yield by Run Order", xlabel="Run order", ylabel="Yield (%)")
    ax.grid(alpha=0.2)
    ax.legend(loc="lower left", ncol=3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "02_yield_control_chart.png", dpi=160)
    plt.close(fig)


def save_chamber_variation(df: pd.DataFrame) -> None:
    chambers = sorted(df["chamber"].unique())
    values = [df.loc[df["chamber"] == chamber, "yield_pct"] for chamber in chambers]
    fig, ax = plt.subplots(figsize=(8, 5))
    plot = ax.boxplot(values, tick_labels=chambers, patch_artist=True)
    for box, color in zip(plot["boxes"], ["#92C5DE", "#D1E5F0", "#F4A582"]):
        box.set_facecolor(color)
    ax.set(
        title="Process Variation by Chamber",
        xlabel="Chamber",
        ylabel="Yield (%)",
    )
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "03_chamber_variation.png", dpi=160)
    plt.close(fig)


def save_correlation_heatmap(corr: pd.DataFrame) -> None:
    short = [
        "Temp dev.",
        "Pressure dev.",
        "Gas dev.",
        "Etch dev.",
        "Alignment dev.",
        "Particles",
        "Yield",
    ]
    fig, ax = plt.subplots(figsize=(8.5, 7))
    image = ax.imshow(corr, cmap="RdBu", vmin=-1, vmax=1)
    ax.set_xticks(range(len(short)), short, rotation=40, ha="right")
    ax.set_yticks(range(len(short)), short)
    for row in range(len(short)):
        for column in range(len(short)):
            value = corr.iloc[row, column]
            ax.text(
                column,
                row,
                f"{value:.2f}",
                ha="center",
                va="center",
                color="white" if abs(value) > 0.5 else "black",
                fontsize=8,
            )
    ax.set_title("Process Parameter Correlations")
    fig.colorbar(image, ax=ax, shrink=0.8, label="Pearson correlation")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "04_correlation_heatmap.png", dpi=160)
    plt.close(fig)


def save_driver_scatter(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    drivers = [
        ("particle_count", "Particle count"),
        ("alignment_deviation_um", "Absolute alignment offset (µm)"),
        ("etch_time_deviation_s", "Absolute etch-time deviation (s)"),
    ]
    for ax, (column, label) in zip(axes, drivers):
        ax.scatter(df[column], df["yield_pct"], alpha=0.42, s=17, color=COLORS["blue"])
        coefficients = np.polyfit(df[column], df["yield_pct"], 1)
        x_line = np.linspace(df[column].min(), df[column].max(), 100)
        ax.plot(x_line, np.polyval(coefficients, x_line), color=COLORS["orange"])
        ax.set_xlabel(label)
        ax.grid(alpha=0.2)
    axes[0].set_ylabel("Yield (%)")
    fig.suptitle("Leading Observational Yield Drivers")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "05_process_drivers.png", dpi=160)
    plt.close(fig)


def save_doe_interaction(doe: pd.DataFrame) -> None:
    means = (
        doe.groupby(["temperature_c", "pressure_mtorr"], as_index=False)["yield_pct"]
        .mean()
        .sort_values("temperature_c")
    )
    fig, ax = plt.subplots(figsize=(8, 5))
    for pressure, group in means.groupby("pressure_mtorr"):
        ax.plot(
            group["temperature_c"],
            group["yield_pct"],
            marker="o",
            linewidth=2,
            label=f"{pressure:.0f} mTorr",
        )
    ax.set(
        title="2x2 DOE Interaction Plot",
        xlabel="Temperature (°C)",
        ylabel="Mean yield (%)",
        xticks=[395, 405],
    )
    ax.grid(alpha=0.25)
    ax.legend(title="Pressure")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "06_doe_interaction.png", dpi=160)
    plt.close(fig)


def build_report(
    df: pd.DataFrame,
    defects: pd.DataFrame,
    corr: pd.DataFrame,
    doe: pd.DataFrame,
    effects: pd.DataFrame,
) -> str:
    chamber_stats = (
        df.groupby("chamber")["yield_pct"].agg(["mean", "std", "count"]).round(3)
    )
    driver_corr = (
        corr["yield_pct"].drop("yield_pct").sort_values().rename("correlation")
    )
    doe_means = (
        doe.groupby(["temperature_c", "pressure_mtorr"])["yield_pct"]
        .mean()
        .unstack()
        .round(3)
    )
    top_two_share = defects.head(2)["percentage"].sum()
    worst_chamber = chamber_stats["mean"].idxmin()
    interaction_effect = effects.loc[
        effects["term"] == "Temperature x Pressure", "effect"
    ].iat[0]
    temp_effect = effects.loc[effects["term"] == "Temperature", "effect"].iat[0]
    pressure_effect = effects.loc[effects["term"] == "Pressure", "effect"].iat[0]
    beyond_limits = int(
        (
            np.abs(df["yield_pct"] - df["yield_pct"].mean())
            > 3 * df["yield_pct"].std(ddof=1)
        ).sum()
    )

    return f"""# Wafer Yield Analysis Report

## Executive summary

This synthetic study analyzed **{len(df)} production wafers** across three
chambers. Mean yield was **{df['yield_pct'].mean():.2f}%**. The Pareto analysis
identified **{defects.iloc[0]['defect_type']}** and
**{defects.iloc[1]['defect_type']}** as the two largest defect categories,
together representing **{top_two_share:.1f}%** of recorded defects.

The observational evidence points to particle loading, alignment deviation, and
etch-time deviation as the leading yield-loss signals. Chamber **{worst_chamber}**
had the lowest mean yield. A separate balanced 2x2 experiment found a
**{interaction_effect:.2f} percentage-point temperature-by-pressure effect**,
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
  {len(doe) // 4} replicates per treatment.

The 3-sigma plot is a screening visualization rather than a formal SPC control
chart because the synthetic observations are individual wafers and rational
subgroups were not defined. It flagged **{beyond_limits}** wafers.

## Defect Pareto

{defects.round(2).to_markdown(index=False)}

![Defect Pareto](figures/01_defect_pareto.png)

## Process variation

{chamber_stats.to_markdown()}

![Yield control chart](figures/02_yield_control_chart.png)

![Chamber variation](figures/03_chamber_variation.png)

Chamber comparisons are observational: chamber assignment was not randomized,
so recipe mix, maintenance state, or incoming material may confound the result.

## Process parameters and yield

{driver_corr.round(3).to_frame().to_markdown()}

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

{doe_means.to_markdown()}

Estimated full low-to-high effects:

{effects.round(3).to_markdown(index=False)}

![DOE interaction](figures/06_doe_interaction.png)

The estimated temperature main effect was **{temp_effect:.2f} points**, the
pressure main effect was **{pressure_effect:.2f} points**, and their interaction
was **{interaction_effect:.2f} points**. These are simulated estimates from a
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
"""


def main() -> None:
    make_directories()
    production = generate_production_data()
    doe = generate_doe_data()
    defects = defect_summary(production)
    correlations = correlation_summary(production)
    effects = doe_effects(doe)

    production.to_csv(DATA_DIR / "wafer_production_data.csv", index=False)
    doe.to_csv(DATA_DIR / "doe_experiment_data.csv", index=False)
    defects.to_csv(DATA_DIR / "defect_pareto.csv", index=False)
    correlations.to_csv(DATA_DIR / "process_correlations.csv")
    effects.to_csv(DATA_DIR / "doe_effects.csv", index=False)

    save_pareto(defects)
    save_control_chart(production)
    save_chamber_variation(production)
    save_correlation_heatmap(correlations)
    save_driver_scatter(production)
    save_doe_interaction(doe)

    report = build_report(production, defects, correlations, doe, effects)
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Analysis complete: {REPORT_PATH}")


if __name__ == "__main__":
    main()
