% CALCULATE_NEURAL_HOMEOSTASIS Calculate neural homeostasis from BOLD data.
%
% BOLD_data must already be present in the MATLAB workspace as a numeric
% matrix arranged as time points x ROIs. No temporal band-pass filtering is
% applied here or within metastability_calculation.m.

sigma_R = metastability_calculation(BOLD_data, 5);
NH = 1 - sigma_R;
