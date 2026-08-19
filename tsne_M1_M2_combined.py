"""Create participant-by-period t-SNE visualizations for M1 and M2.

M1 is represented by six substates: S1, S5, S10, S12, S13, and S14.
M2 is represented by eight substates: S2, S3, S4, S6, S7, S8, S9, and S11.

For each metastate, observations from all four stress periods are combined
before fitting a single t-SNE model. This ensures that period distributions
within the same panel are represented in a common t-SNE coordinate system.
The M1 and M2 coordinate systems are fitted independently and should not be
compared numerically across panels.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.manifold import TSNE


# Input and output paths. Place data1.xlsx and data2.xlsx in the same folder
# as this script, or modify these paths as needed.
SCRIPT_DIR = Path(__file__).resolve().parent
M1_INPUT_FILE = SCRIPT_DIR / "data1.xlsx"
M2_INPUT_FILE = SCRIPT_DIR / "data2.xlsx"
OUTPUT_PNG = SCRIPT_DIR / "tSNE_M1_M2_combined.png"
OUTPUT_SVG = SCRIPT_DIR / "tSNE_M1_M2_combined.svg"

# Period labels and their corresponding prefixes in the input files.
PERIOD_PREFIXES = {
    "Anticipation": "rest1",
    "Exposure 1": "run1",
    "Exposure 2": "run2",
    "Recovery": "rest2",
}

# Substate assignments for the two metastates.
M1_STATE_IDS = [1, 5, 10, 12, 13, 14]
M2_STATE_IDS = [2, 3, 4, 6, 7, 8, 9, 11]

# Colors used consistently across the two panels.
PERIOD_COLORS = {
    "Anticipation": (11 / 255, 82 / 255, 183 / 255),
    "Exposure 1": (205 / 255, 188 / 255, 180 / 255),
    "Exposure 2": (255 / 255, 0 / 255, 0 / 255),
    "Recovery": (135 / 255, 195 / 255, 229 / 255),
}


def prepare_metastate_data(data, state_ids, metastate_name):
    """Combine participant-level occupancy vectors across stress periods.

    Rows containing missing or non-finite values in the required substate
    columns are excluded within the corresponding period.
    """

    period_matrices = []
    period_labels = []
    participant_rows = []

    for period, prefix in PERIOD_PREFIXES.items():
        columns = [f"{prefix}_{state_id}" for state_id in state_ids]
        missing_columns = [column for column in columns if column not in data.columns]

        if missing_columns:
            missing_text = ", ".join(missing_columns)
            raise KeyError(
                f"Missing columns for {metastate_name} during {period}: "
                f"{missing_text}"
            )

        period_data = data[columns].apply(pd.to_numeric, errors="coerce")
        valid_rows = np.isfinite(period_data.to_numpy()).all(axis=1)

        if not valid_rows.all():
            excluded_count = int((~valid_rows).sum())
            print(
                f"{metastate_name}, {period}: excluded {excluded_count} row(s) "
                "containing missing or non-finite values."
            )

        valid_data = period_data.loc[valid_rows].to_numpy(dtype=float)
        period_matrices.append(valid_data)
        period_labels.extend([period] * valid_data.shape[0])

        # Store one-based source row numbers for reproducibility.
        participant_rows.extend((np.flatnonzero(valid_rows) + 1).tolist())

    combined_data = np.vstack(period_matrices)

    return (
        combined_data,
        np.asarray(period_labels, dtype=object),
        np.asarray(participant_rows, dtype=int),
    )


def run_tsne(combined_data, random_state=42, perplexity=30.0):
    """Fit a two-dimensional t-SNE model to the combined observations."""

    n_observations = combined_data.shape[0]
    if n_observations < 3:
        raise ValueError("At least three complete observations are required for t-SNE.")

    # Scikit-learn requires perplexity to be smaller than the sample size.
    effective_perplexity = min(perplexity, float(n_observations - 1))

    model = TSNE(
        n_components=2,
        perplexity=effective_perplexity,
        init="pca",
        learning_rate="auto",
        random_state=random_state,
    )

    return model.fit_transform(combined_data)


def save_coordinates(output_file, embedding, labels, participant_rows):
    """Save t-SNE coordinates and source-row information as a CSV file."""

    coordinates = pd.DataFrame(
        {
            "Period": labels,
            "ParticipantRow": participant_rows,
            "tSNE1": embedding[:, 0],
            "tSNE2": embedding[:, 1],
        }
    )
    coordinates.to_csv(output_file, index=False)


def plot_metastate(ax, embedding, labels, title):
    """Plot one metastate embedding with points colored by stress period."""

    for period in PERIOD_PREFIXES:
        period_mask = labels == period
        ax.scatter(
            embedding[period_mask, 0],
            embedding[period_mask, 1],
            color=PERIOD_COLORS[period],
            label=period,
            s=42,
            alpha=0.78,
            edgecolors="none",
        )

    ax.set_title(title, fontsize=16, fontweight="bold")
    ax.set_xlabel("t-SNE 1", fontsize=13)
    ax.set_ylabel("t-SNE 2", fontsize=13)
    ax.tick_params(labelsize=11)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def main():
    """Run the M1 and M2 analyses and save the combined figure."""

    m1_data = pd.read_excel(M1_INPUT_FILE)
    m2_data = pd.read_excel(M2_INPUT_FILE)

    m1_matrix, m1_labels, m1_rows = prepare_metastate_data(
        m1_data, M1_STATE_IDS, "M1"
    )
    m2_matrix, m2_labels, m2_rows = prepare_metastate_data(
        m2_data, M2_STATE_IDS, "M2"
    )

    m1_embedding = run_tsne(m1_matrix)
    m2_embedding = run_tsne(m2_matrix)

    save_coordinates(
        SCRIPT_DIR / "tSNE_M1_coordinates.csv",
        m1_embedding,
        m1_labels,
        m1_rows,
    )
    save_coordinates(
        SCRIPT_DIR / "tSNE_M2_coordinates.csv",
        m2_embedding,
        m2_labels,
        m2_rows,
    )

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
    plot_metastate(axes[0], m1_embedding, m1_labels, "M1 (6 substates)")
    plot_metastate(axes[1], m2_embedding, m2_labels, "M2 (8 substates)")

    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        legend_labels,
        title="Stress period",
        loc="lower center",
        bbox_to_anchor=(0.5, -0.01),
        ncol=4,
        frameon=False,
        fontsize=11,
        title_fontsize=12,
    )

    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(OUTPUT_PNG, dpi=300, bbox_inches="tight")
    fig.savefig(OUTPUT_SVG, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()
