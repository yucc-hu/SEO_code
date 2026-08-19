% MODULATE_NENGLIANG
% Test the moderating effects of multisystem factors on the associations
% between entropy measures and psychopathological symptoms. Raw interaction
% P values and row-wise Benjamini-Hochberg FDR-adjusted P values are written
% to separate Excel workbooks.

% Read the input data.
data = readtable('for_modulate.xls');

% Obtain the variable names.
varNames = data.Properties.VariableNames;

% Define column indices.
% Columns 1-8: entropy measures (X)
% Columns 9-14: psychopathological symptoms (Y)
% Columns 15-end: multisystem moderators (M)
X_cols = 1:8;
Y_cols = 9:14;
M_cols = 15:width(data);

% Obtain the names of the predictors, outcomes, and moderators.
X_names = varNames(X_cols);
Y_names = varNames(Y_cols);
M_names = varNames(M_cols);

% Specify output files.
raw_output_file = 'modulate_pvalues.xlsx';
fdr_output_file = 'modulate_pvalues_rowwise_FDR.xlsx';

% Initialize structures for storing raw and FDR-adjusted results.
result = struct();
result_FDR = struct();

% Iterate over psychopathological symptom outcomes.
for y_idx = 1:length(Y_cols)
    y_col = Y_cols(y_idx);
    y_name = Y_names{y_idx};

    % Initialize the matrix of interaction P values. NaN is retained when
    % a model cannot be estimated.
    p_matrix = nan(length(X_cols), length(M_cols));

    % Iterate over entropy predictors.
    for x_idx = 1:length(X_cols)
        x_col = X_cols(x_idx);

        % Iterate over multisystem moderators.
        for m_idx = 1:length(M_cols)
            m_col = M_cols(m_idx);

            % Extract the predictor, outcome, and moderator.
            X = data{:, x_col};
            Y = data{:, y_col};
            M = data{:, m_col};

            % Exclude observations with missing or non-finite values from
            % the current model only.
            valid_rows = isfinite(X) & isfinite(Y) & isfinite(M);

            % At least five complete observations are required to estimate
            % the intercept, three regression terms, and residual variance.
            if sum(valid_rows) < 5
                continue;
            end

            X_model = X(valid_rows);
            Y_model = Y(valid_rows);
            M_model = M(valid_rows);
            XM_model = X_model .* M_model;

            % Fit the moderation model: Y = b0 + b1*X + b2*M + b3*(X*M).
            tbl = table(X_model, M_model, XM_model, Y_model, ...
                'VariableNames', {'X', 'M', 'XM', 'Y'});

            try
                lm = fitlm(tbl, 'Y ~ X + M + XM');

                % Extract the P value of the X-by-M interaction term.
                if ismember('XM', lm.Coefficients.Properties.RowNames)
                    p_matrix(x_idx, m_idx) = ...
                        lm.Coefficients{'XM', 'pValue'};
                end
            catch
                % Retain NaN if the model cannot be estimated because of
                % insufficient variability, rank deficiency, or other
                % numerical problems.
                p_matrix(x_idx, m_idx) = NaN;
            end
        end
    end

    % Apply the Benjamini-Hochberg procedure separately to each row. Thus,
    % P values are adjusted across moderators within each entropy-symptom
    % model. Missing P values are excluded from the number of tests.
    q_matrix = bh_fdr_by_row(p_matrix);

    % Convert the raw and adjusted matrices to labelled tables.
    p_table = array2table(p_matrix, ...
        'VariableNames', M_names, 'RowNames', X_names);
    q_table = array2table(q_matrix, ...
        'VariableNames', M_names, 'RowNames', X_names);

    % Store the results in the MATLAB workspace.
    result.(y_name) = p_table;
    result_FDR.(y_name) = q_table;

    % Write each symptom outcome to a separate sheet. The first workbook
    % contains raw interaction P values, and the second contains row-wise
    % FDR-adjusted P values (q values).
    writetable(p_table, raw_output_file, ...
        'Sheet', y_name, 'WriteRowNames', true);
    writetable(q_table, fdr_output_file, ...
        'Sheet', y_name, 'WriteRowNames', true);
end


function q_matrix = bh_fdr_by_row(p_matrix)
% BH_FDR_BY_ROW Apply the Benjamini-Hochberg FDR procedure independently
% to each row of a P-value matrix while ignoring NaN values.

q_matrix = nan(size(p_matrix));

for row_idx = 1:size(p_matrix, 1)
    p_row = p_matrix(row_idx, :);
    valid_tests = isfinite(p_row);
    p_valid = p_row(valid_tests);

    if isempty(p_valid)
        continue;
    end

    % Sort the valid P values in ascending order.
    [p_sorted, sort_order] = sort(p_valid);
    n_tests = numel(p_sorted);

    % Calculate the initial Benjamini-Hochberg adjusted values.
    q_sorted = p_sorted .* n_tests ./ (1:n_tests);

    % Enforce monotonicity from the largest to the smallest P value.
    for rank_idx = n_tests-1:-1:1
        q_sorted(rank_idx) = min(q_sorted(rank_idx), ...
            q_sorted(rank_idx + 1));
    end

    % Restrict adjusted values to the interval [0, 1].
    q_sorted = min(q_sorted, 1);

    % Restore the original moderator order.
    q_valid = nan(size(p_valid));
    q_valid(sort_order) = q_sorted;
    q_matrix(row_idx, valid_tests) = q_valid;
end

end
