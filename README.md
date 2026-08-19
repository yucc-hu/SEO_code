# Dynamic Brain-State Energy Allocation Across Stress-Coping Modes

This repository contains the analysis code accompanying the manuscript **“Dynamic brain-state energy allocation across stress-coping modes links to psychopathological vulnerability.”** The code implements hidden Markov modelling of stress-related brain dynamics, neural homeostasis and integration–segregation analyses, multisystem moderation models, regional regression-coefficient comparisons, and participant-level t-SNE visualization.

## Repository contents

| File | Description |
| --- | --- |
| `HMM.m` | Fits a group-level 14-state Gaussian hidden Markov model to time series from 12 large-scale brain networks using HMM-MAR. The script performs repeated model estimation and derives state means, fractional occupancy, switching rate, state lifetimes, and transition-related measures. |
| `ISD_calculation.m` | Calculates the integration–segregation difference (ISD) using a multi-threshold approach. Integration is defined as mean multilevel global efficiency, segregation as the mean multilevel clustering coefficient, and `ISD = integration - segregation`. |
| `neural_homeostasis__calculation.m` | Main script for calculating neural homeostasis from BOLD time series. It calls `metastability_calculation.m` with a five-TR moving window and computes `NH = 1 - sigma_R`. |
| `metastability_calculation.m` | Calculates instantaneous Hilbert phases, the Kuramoto order parameter, and its moving standard deviation (`sigma_R`) as an index of metastability. No additional temporal filtering is performed within this function. |
| `modulate.m` | Fits linear moderation models for entropy–psychopathology associations. It handles missing data model by model, extracts interaction P values, and applies row-wise Benjamini–Hochberg FDR correction across moderators separately within each entropy–symptom model. |
| `plot_regression_coefficients.py` | Visualizes regional regression-coefficient distributions using violin plots, boxplots, and parcel-level observations. Matching M1–M2 columns are compared using two-sided paired t-tests, followed by Bonferroni correction. |
| `tsne_M1_M2_combined.py` | Generates participant-by-period t-SNE visualizations for M1 and M2. Observations from all four periods are combined before fitting one common embedding within each metastate. |
| `README.md` | Provides an overview of the repository, software requirements, expected inputs, and usage instructions. |

## Analysis overview

The analyses include 71 participants and four analysed periods: anticipation, Exposure 1, Exposure 2, and recovery. Hidden Markov modelling was applied to time series extracted from 12 large-scale brain networks. Fourteen substates were estimated and grouped into two metastates:

- **M1:** S1, S5, S10, S12, S13, and S14;
- **M2:** S2, S3, S4, S6, S7, S8, S9, and S11.

M1 and M2 were subsequently characterized using occupancy-based entropy, state-transition properties, neural homeostasis, integration–segregation balance, behavioural associations, and multisystem moderation analyses.

## Software requirements

### MATLAB

- MATLAB
- Signal Processing Toolbox
- Statistics and Machine Learning Toolbox
- [HMM-MAR](https://github.com/OHBA-analysis/HMM-MAR)
- [Brain Connectivity Toolbox](https://sites.google.com/site/bctnet/)

`HMM.m` additionally calls the custom functions `summary_measures.m` and `getMaskedTransProbMats.m` and requires the corresponding period mask. These files must be available on the MATLAB path if the relevant lines are retained.

### Python

- Python 3
- NumPy
- pandas
- Matplotlib
- seaborn
- SciPy
- scikit-learn
- openpyxl

The Python dependencies can be installed using:

```bash
pip install numpy pandas matplotlib seaborn scipy scikit-learn openpyxl
```

## Usage

### 1. Hidden Markov modelling

Edit the HMM-MAR path, input-data directory, mask path, and output directory at the beginning of `HMM.m`. The script expects one MATLAB file per participant containing a time-by-network matrix with four consecutive periods.

The segment-length vector `T` must exactly match the observations in each participant file. The current script specifies:

```matlab
T{j} = [240 124 124 240];
```

This setting should be changed if the final preprocessed time-series lengths differ. The script fits a fixed 14-state model 100 times and saves each repetition and its summary measures.

### 2. Neural homeostasis

Prepare `BOLD_data` as a numeric matrix arranged as time points × networks or regions, and then run:

```matlab
run('neural_homeostasis__calculation.m')
```

The script returns:

- `sigma_R`: the moving standard deviation of the Kuramoto order parameter;
- `NH`: neural homeostasis, calculated as `1 - sigma_R`.

The input data are analysed without additional filtering in these two scripts.

### 3. Integration–segregation difference

Prepare functional-connectivity matrices calculated without and with global signal regression, and run:

```matlab
[ISD, integration, segregation, ML_efficiency, ML_clustering] = ...
    ISD_calculation(FC_noGSR, FC_GSR);
```

The function evaluates binary networks at thresholds from 0.01 to 1.00 in increments of 0.01.

### 4. Moderation analysis

Place `for_modulate.xls` in the working directory. The expected column organization is:

- columns 1–8: entropy predictors;
- columns 9–14: psychopathological symptom outcomes;
- columns 15 onward: multisystem moderators.

Run:

```matlab
modulate
```

The script generates:

- `modulate_pvalues.xlsx`: raw interaction P values;
- `modulate_pvalues_rowwise_FDR.xlsx`: row-wise Benjamini–Hochberg adjusted P values (`q` values).

Missing or non-finite observations are excluded separately for each moderation model.

### 5. Regional regression-coefficient plots

Place `social_anx.xlsx` in the same directory as `plot_regression_coefficients.py`, and run:

```bash
python plot_regression_coefficients.py
```

The script detects matching M1 and M2 column pairs, performs pairwise-complete two-sided paired t-tests, applies Bonferroni correction across detected comparisons, and exports the figure and statistical results.

### 6. M1 and M2 t-SNE visualization

Place the following files in the same directory as `tsne_M1_M2_combined.py`:

- `data1.xlsx`: participant-level M1 substate occupancy data;
- `data2.xlsx`: participant-level M2 substate occupancy data.

Required columns follow the format `period_state`, including prefixes `rest1`, `run1`, `run2`, and `rest2`, for example `rest1_1` and `run1_5`.

Run:

```bash
python tsne_M1_M2_combined.py
```

The script saves:

- the combined M1/M2 figure in PNG and SVG formats;
- `tSNE_M1_coordinates.csv`;
- `tSNE_M2_coordinates.csv`.

The four periods share a common coordinate system within each metastate. However, t-SNE axes and absolute coordinates should not be interpreted quantitatively, and the independently fitted M1 and M2 coordinates should not be compared numerically.

## Reproducibility notes

- Replace all computer-specific absolute paths before running the MATLAB scripts.
- Confirm that participant order, variable order, and HMM segment lengths match the final analysed data.
- `HMM.m` fits only `K = 14`; model-order selection is not performed by this script.
- The 100 HMM repetitions are saved separately, but the current script does not automatically select a final repetition. The model-selection rule used for the reported results should therefore be documented separately.
- t-SNE uses `random_state = 42` for reproducibility.
- Raw participant-level neuroimaging and phenotypic data are not included in this repository.

## Data availability

The repository contains analysis code only. Access to de-identified data or derived measures is subject to participant consent, institutional requirements, and the data-availability statement in the accompanying manuscript.

## Citation

If you use this code, please cite the accompanying manuscript and the original software or methodological sources relevant to the analysis, including HMM-MAR and the Brain Connectivity Toolbox.

## Contact

For questions about the code or analysis, please contact the corresponding author of the accompanying manuscript.
