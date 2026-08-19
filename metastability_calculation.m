function sigma_R = metastability_calculation(BOLD_data, window_size)
% METASTABILITY_CALCULATION Compute the temporal variability of global
% phase synchrony from ROI-level BOLD time series.
%
% Inputs
%   BOLD_data  - Numeric matrix arranged as time points x ROIs.
%   window_size - Positive integer specifying the moving-window length in
%                 TRs (use 5 for the analysis reported in the manuscript).
%
% Output
%   sigma_R    - Moving standard deviation of the Kuramoto order parameter.
%
% No temporal band-pass filtering is applied in this function. BOLD_data is
% therefore analysed exactly as supplied.

% Validate the input data and window length.
if ~isnumeric(BOLD_data) || ~ismatrix(BOLD_data) || isempty(BOLD_data)
    error('BOLD_data must be a nonempty numeric matrix arranged as time points x ROIs.');
end

if any(~isfinite(BOLD_data(:)))
    error('BOLD_data must not contain NaN or Inf values.');
end

if ~isscalar(window_size) || window_size < 1 || ...
        window_size ~= floor(window_size)
    error('window_size must be a positive integer expressed in TRs.');
end

[n_time_points, n_rois] = size(BOLD_data);

if window_size > n_time_points
    error('window_size cannot exceed the number of time points.');
end

% Preallocate the instantaneous phase and order-parameter arrays. The
% number of ROIs is determined directly from the input data rather than
% being hard-coded.
phases = nan(n_time_points, n_rois);
order_param = nan(n_time_points, 1);

% Obtain the analytic signal and instantaneous phase for each ROI using
% the Hilbert transform.
for roi = 1:n_rois
    time_series = BOLD_data(:, roi);
    analytic_signal = hilbert(time_series);
    phases(:, roi) = angle(analytic_signal);
end

% Calculate the Kuramoto order parameter at each time point:
% R(t) = abs((1/N) * sum(exp(1i * theta_j(t)))), j = 1, ..., N.
for t = 1:n_time_points
    order_param(t) = abs(mean(exp(1i * phases(t, :))));
end

% Estimate the temporal variability of global phase synchrony as the
% moving standard deviation of R(t). MATLAB uses shortened windows at the
% beginning and end of the time series by default.
sigma_R = movstd(order_param, window_size);

end

% Example used in the manuscript analysis:
% sigma_R = metastability_calculation(BOLD_data, 5);
% NH = 1 - sigma_R;
