# Dynamic Brain-State Energy Allocation Across Stress-Coping Modes

This repository contains the analysis code associated with the manuscript **“Dynamic brain-state energy allocation across stress-coping modes links to psychopathological vulnerability.”** The code supports the characterization of dynamic brain states during acute stress, including hidden Markov modelling, metastate-level neural metrics, brain–behaviour analyses, and visualization.

## Overview

The analyses were conducted in 71 participants across four analysed periods: anticipation (pre-task rest), Exposure 1 (Run 1), Exposure 2 (Run 2), and recovery (post-stress rest). Hidden Markov modelling was applied to time series extracted from 12 large-scale brain networks. Fourteen substates were estimated and subsequently grouped into two metastates: a task-oriented metastate (M1) and a negative-thought-oriented metastate (M2).

The repository includes code for:

- estimating HMM states and state-dynamic measures;
- calculating neural homeostasis from the temporal variability of phase synchrony;
- calculating the integration–segregation difference (ISD);
- testing moderation effects of psychological, behavioural, social, and endocrine factors;
- visualizing participant-level metastate distributions using t-SNE;
- conducting SPM multiple-regression analyses of brain activation and behavioural variables; and
- generating violin, box, and scatter plots.

## Code files

| File | Description |
| --- | --- |
| `HMM.m` | Fits a group-level 14-state Gaussian HMM using HMM-MAR. The current configuration uses an observation model with state-specific means and full covariance matrices (`order = 0`, `zeromean = 0`, and `covtype = 'full'`). It calculates fractional occupancy, switching rate, state lifetimes, and transition-related measures across repeated model fits. |
| `metastability_calculation.m` | Computes the instantaneous Kuramoto order parameter from Hilbert phases and estimates metastability as the moving standard deviation of the order parameter. Neural homeostasis is subsequently defined as `NH = 1 - sigma_R`. No additional narrow-band filter is applied within this function. |
| `ISD_calculation.m` | Calculates multilevel global efficiency and clustering across 100 proportional thresholds and defines ISD as mean multilevel efficiency minus mean multilevel clustering. |
| `modulate_nengliang.m` | Fits linear moderation models of the form `Y ~ X + M + X*M` for combinations of entropy predictors, psychopathological outcomes, and multisystem moderators. The interaction-term P values are exported to separate Excel worksheets. |
| `tsne.py` | Applies t-SNE to participant-level M1 occupancy distributions and visualizes the four analysed periods. |
| `tsne2.py` | Applies the corresponding procedure to participant-level M2 occupancy distributions. |
| `run1_m1.m` | Runs SPM12 multiple-regression models relating participant-level behavioural measures to contrast images and generates positive and negative regression contrasts. |
| `untitled0.py` | Generates violin, box, and scatter plots for regional or model-derived values. This script performs visualization only and does not conduct a statistical t-test. |

## Input data

### HMM analysis

`HMM.m` expects one MATLAB data file per participant. Each file should contain a time-by-feature matrix with 12 network time series arranged as four consecutive segments:

1. anticipation/pre-task rest;
2. Run 1 stress-minus-control contrast;
3. Run 2 stress-minus-control contrast; and
4. recovery/post-stress rest.

The segment-length vector `T` must exactly match the number and order of observations in each participant file. The current script uses:

```matlab
T{j} = [240 124 124 240];
```

This value should be verified against the final preprocessed data before the analysis is reproduced. If five initial volumes were removed from a 235-TR resting-state acquisition, the corresponding resting-state length would instead be 230 TR.

The task contrast, nuisance regression, temporal filtering, and removal of cue and inter-block rest periods are assumed to have been completed before the participant files are passed to `HMM.m`.

### Moderation analysis

`modulate_nengliang.m` expects `for_modulate.xls`, organized as follows:

- columns 1–8: entropy predictors;
- columns 9–14: psychopathological symptom variables; and
- columns 15 onward: multisystem moderators.

Missing observations should be removed model by model before estimation. Benjamini–Hochberg FDR correction should be applied across the tested moderators separately within each entropy–symptom model (41 corrections per row in the reported analysis).

### t-SNE analysis

The t-SNE scripts expect participant-level occupancy measures for the substates assigned to M1 or M2. Columns are named by period and state, for example `rest1_1`, `run1_1`, `run2_1`, and `rest2_1`. Input paths and output paths must be updated for the local environment.

### SPM regression

`run1_m1.m` expects participant-level NIfTI contrast images and an Excel file containing behavioural variables in the same participant order. The current script uses absolute Windows paths that must be replaced before execution.

## Software requirements

### MATLAB

- MATLAB with the Signal Processing Toolbox and Statistics and Machine Learning Toolbox
- [HMM-MAR](https://github.com/OHBA-analysis/HMM-MAR)
- [Brain Connectivity Toolbox](https://sites.google.com/site/bctnet/)
- SPM12
- custom functions used by `HMM.m`, including `summary_measures.m` and `getMaskedTransProbMats.m`

### Python

- Python 3
- NumPy
- pandas
- Matplotlib
- seaborn
- scikit-learn
- openpyxl or another Excel-compatible pandas engine

## Suggested analysis sequence

1. Preprocess the fMRI time series and generate the task stress-minus-control contrast series.
2. Arrange each participant’s four period-specific time series in a single input file.
3. Fit the group-level HMM and retain the prespecified or selected model fit.
4. Derive state occupancy, switching, lifetime, and transition measures.
5. Group the 14 substates into M1 and M2 and calculate metastate-level entropy and related metrics.
6. Calculate neural homeostasis and ISD.
7. Conduct brain–behaviour and multisystem moderation analyses.
8. Apply the prespecified multiple-comparison corrections and generate the figures.

## Reproducibility notes

- All absolute file paths in the scripts must be replaced with paths appropriate to the local system.
- The current HMM script fits 100 repetitions but does not automatically select the final repetition. The final model-selection rule, such as the lowest free energy, should be stated explicitly and implemented before public release.
- The current HMM script fits only `K = 14`; it does not independently compare alternative values of K. A claim that 14 states are “optimal” therefore requires separate model-order-selection results.
- `hmm.P` and `getTransProbs(hmm)` describe model-level transition probabilities. Period-specific transition matrices depend on the custom masking function and its accompanying period masks.
- In `metastability_calculation.m`, phase-array preallocation should use `width(BOLD_data)` rather than a fixed value of 450. This change is required when the input contains the 12 network time series described in the manuscript.
- The current t-SNE scripts fit a separate embedding for each period and then overlay the results. Because coordinates from independently fitted t-SNE models are not directly comparable, a formal between-period visualization should concatenate the observations first and fit one common embedding.
- A random seed or saved random-number-generator state should be used for stochastic analyses, particularly repeated HMM estimation and t-SNE.
- The dimensions and ordering of all input data should be checked before execution. Participant identifiers should be matched explicitly rather than inferred only from row order.

## Data availability

The repository contains analysis code but not identifiable participant-level data. De-identified data or derived measures may be made available in accordance with the study consent, institutional requirements, and the data-availability statement of the manuscript.

## Citation

If this code is used, please cite the accompanying manuscript and the original software or methodological sources relevant to each analysis, including HMM-MAR, SPM12, and the Brain Connectivity Toolbox.

## Contact

For questions about the code or analysis, please contact the corresponding author of the accompanying manuscript.
