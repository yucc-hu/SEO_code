"""Plot regional regression-coefficient distributions for social anxiety.

The script draws violin plots with embedded boxplots and jittered parcel-level
observations. Columns containing matching M1 and M2 labels are compared using
two-sided paired t-tests. P values are Bonferroni-adjusted across all detected
M1-M2 comparisons and are exported together with the descriptive statistics.
"""

from pathlib import Path
import re

import matplotlib.pyplot as plt
from matplotlib import cm
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import ttest_rel


# Place social_anx.xlsx in the same folder as this script, or modify the path.
SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "social_anx.xlsx"
OUTPUT_PNG = SCRIPT_DIR / "social_anxiety_regression_coefficients.png"
OUTPUT_SVG = SCRIPT_DIR / "social_anxiety_regression_coefficients.svg"
OUTPUT_STATS = SCRIPT_DIR / "social_anxiety_paired_ttests.csv"


def detect_metastate_pairs(column_names):
    """Identify columns that differ only by an M1 versus M2 label."""

    names = [str(name) for name in column_names]
    case_insensitive_lookup = {name.lower(): name for name in names}
    m1_pattern = re.compile(r"(?<![A-Za-z0-9])M1(?![A-Za-z0-9])", re.IGNORECASE)

    pairs = []
    for m1_name in names:
        if not m1_pattern.search(m1_name):
            continue

        expected_m2 = m1_pattern.sub("M2", m1_name, count=1)
        m2_name = case_insensitive_lookup.get(expected_m2.lower())

        if m2_name is None:
            continue

        comparison_label = m1_pattern.sub("", m1_name, count=1)
        comparison_label = re.sub(r"[_\-\s]+", " ", comparison_label).strip()
        comparison_label = comparison_label or "M1-M2 comparison"
        pairs.append((comparison_label, m1_name, m2_name))

    return pairs


def paired_ttests_with_bonferroni(data, pairs):
    """Run pairwise-complete paired t-tests and Bonferroni correction."""

    rows = []

    for comparison, m1_name, m2_name in pairs:
        paired_values = data[[m1_name, m2_name]].apply(
            pd.to_numeric, errors="coerce"
        )
        paired_values = paired_values.replace([np.inf, -np.inf], np.nan).dropna()

        n_pairs = len(paired_values)
        if n_pairs < 2:
            t_value = np.nan
            p_value = np.nan
        else:
            t_value, p_value = ttest_rel(
                paired_values[m1_name],
                paired_values[m2_name],
                alternative="two-sided",
            )

        rows.append(
            {
                "Comparison": comparison,
                "M1_column": m1_name,
                "M2_column": m2_name,
                "n_pairs": n_pairs,
                "M1_mean": paired_values[m1_name].mean(),
                "M1_SD": paired_values[m1_name].std(ddof=1),
                "M2_mean": paired_values[m2_name].mean(),
                "M2_SD": paired_values[m2_name].std(ddof=1),
                "Mean_difference_M1_minus_M2": (
                    paired_values[m1_name] - paired_values[m2_name]
                ).mean(),
                "t": t_value,
                "df": n_pairs - 1 if n_pairs >= 2 else np.nan,
                "P_raw": p_value,
            }
        )

    results = pd.DataFrame(rows)

    if results.empty:
        return results

    valid_tests = results["P_raw"].notna()
    n_tests = int(valid_tests.sum())
    results["P_Bonferroni"] = np.nan

    if n_tests > 0:
        results.loc[valid_tests, "P_Bonferroni"] = np.minimum(
            results.loc[valid_tests, "P_raw"] * n_tests,
            1.0,
        )

    return results


def significance_label(p_value):
    """Convert a corrected P value to a conventional significance label."""

    if not np.isfinite(p_value):
        return "n/a"
    if p_value < 0.001:
        return "***"
    if p_value < 0.01:
        return "**"
    if p_value < 0.05:
        return "*"
    return "n.s."


def add_pairwise_annotations(ax, data, results):
    """Add Bonferroni-corrected M1-M2 significance brackets to the plot."""

    if results.empty:
        return

    column_positions = {name: index for index, name in enumerate(data.columns)}
    numeric_values = data.apply(pd.to_numeric, errors="coerce").to_numpy()
    finite_values = numeric_values[np.isfinite(numeric_values)]

    if finite_values.size == 0:
        return

    value_min = float(np.min(finite_values))
    value_max = float(np.max(finite_values))
    value_range = max(value_max - value_min, 1e-9)
    bracket_height = 0.018 * value_range
    text_offset = 0.012 * value_range
    highest_annotation = value_max

    for _, result in results.iterrows():
        m1_name = result["M1_column"]
        m2_name = result["M2_column"]

        if m1_name not in column_positions or m2_name not in column_positions:
            continue

        x1 = column_positions[m1_name]
        x2 = column_positions[m2_name]
        pair_values = data[[m1_name, m2_name]].apply(pd.to_numeric, errors="coerce")
        pair_array = pair_values.to_numpy()
        finite_pair_values = pair_array[np.isfinite(pair_array)]
        if finite_pair_values.size == 0:
            continue
        pair_maximum = float(np.max(finite_pair_values))
        y = pair_maximum + 0.06 * value_range

        ax.plot(
            [x1, x1, x2, x2],
            [y, y + bracket_height, y + bracket_height, y],
            color="black",
            linewidth=1.2,
            clip_on=False,
        )
        ax.text(
            (x1 + x2) / 2,
            y + bracket_height + text_offset,
            significance_label(result["P_Bonferroni"]),
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
        )
        highest_annotation = max(
            highest_annotation,
            y + bracket_height + 4 * text_offset,
        )

    current_bottom, current_top = ax.get_ylim()
    ax.set_ylim(current_bottom, max(current_top, highest_annotation))


def create_distribution_plot(data, results):
    """Create and save the violin, box, and parcel-level scatter plot."""

    numeric_data = data.apply(pd.to_numeric, errors="coerce")
    numeric_data = numeric_data.replace([np.inf, -np.inf], np.nan)

    sns.set_theme(style="whitegrid")
    colors = cm.coolwarm(np.linspace(0, 1, len(numeric_data.columns)))

    fig, ax = plt.subplots(figsize=(12, 8))

    # Draw full violin distributions. No split violin is requested because
    # each Excel column represents a separate distribution.
    sns.violinplot(
        data=numeric_data,
        inner=None,
        palette=list(colors),
        cut=0,
        linewidth=1.0,
        ax=ax,
    )

    # Overlay compact boxplots at the center of each violin.
    sns.boxplot(
        data=numeric_data,
        width=0.18,
        color="white",
        showfliers=False,
        boxprops={"edgecolor": "black", "linewidth": 1.0},
        whiskerprops={"color": "black", "linewidth": 1.0},
        capprops={"color": "black", "linewidth": 1.0},
        medianprops={"color": "black", "linewidth": 1.4},
        ax=ax,
    )

    # Add jittered parcel-level observations to reduce point overlap.
    sns.stripplot(
        data=numeric_data,
        color="black",
        alpha=0.45,
        size=3.2,
        jitter=0.16,
        ax=ax,
    )

    add_pairwise_annotations(ax, numeric_data, results)

    ax.set_title(
        "Regional Regression Coefficient Distributions for Social Anxiety",
        fontsize=18,
        fontweight="bold",
        pad=16,
    )
    ax.set_xlabel("Metastate and stress period", fontsize=14, fontweight="bold")
    ax.set_ylabel("Regression coefficient", fontsize=14, fontweight="bold")
    ax.tick_params(axis="both", labelsize=11, width=1.2)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    for spine in ax.spines.values():
        spine.set_linewidth(1.2)

    fig.tight_layout()
    fig.savefig(OUTPUT_PNG, dpi=300, bbox_inches="tight")
    fig.savefig(OUTPUT_SVG, bbox_inches="tight")
    plt.show()


def main():
    """Load the data, perform paired tests, and generate the figure."""

    data = pd.read_excel(INPUT_FILE)
    pairs = detect_metastate_pairs(data.columns)

    if not pairs:
        print(
            "No matching M1-M2 column pairs were detected. The figure will be "
            "generated without paired t-tests or significance annotations."
        )
        results = pd.DataFrame()
    else:
        results = paired_ttests_with_bonferroni(data, pairs)
        results.to_csv(OUTPUT_STATS, index=False)
        print(results.to_string(index=False))

    create_distribution_plot(data, results)


if __name__ == "__main__":
    main()
