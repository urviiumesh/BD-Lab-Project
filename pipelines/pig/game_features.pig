-- Night Market feature engineering in Pig Latin.
-- Input : Hadoop MapReduce output (de-duplicated case rows, headerless CSV).
-- Output: the same rows plus three derived features used by the game:
--   win_low / win_high : lowest and highest level in the 31-session window
--   range_pos          : where the close sits inside that window (0 = low, 1 = high)
--   daily_sigma        : typical daily move (annualised 20-day vol / sqrt(252))
--   move_z             : today's move measured in daily sigmas (a "surprise" score)
raw = LOAD '$INPUT' USING PigStorage(',') AS (
    case_id:chararray, case_title:chararray, case_intro:chararray,
    decision_date:chararray, history_date:chararray, history_index:int,
    sp500:double, vix:double, fed_funds:double, return_1d:double,
    return_5d:double, return_20d:double, vol_5d:double, vol_20d:double,
    vix_change_5d:double, target_date:chararray, target_close:double,
    target_return:double, target_vix:double, target_direction:chararray,
    source:chararray, source_url:chararray,
    asset_code:chararray, asset_label:chararray, ust10y:double,
    curve_2s10s:double, wti:double, cpi_yoy:double, unemployment:double
);
valid = FILTER raw BY case_id IS NOT NULL AND history_date IS NOT NULL AND sp500 IS NOT NULL;
deduped = DISTINCT valid;

by_case = GROUP deduped BY case_id;
bounds = FOREACH by_case GENERATE
    group AS b_case, MIN(deduped.sp500) AS win_low, MAX(deduped.sp500) AS win_high;

joined = JOIN deduped BY case_id, bounds BY b_case;

features = FOREACH joined GENERATE
    deduped::case_id AS case_id, deduped::case_title AS case_title, deduped::case_intro AS case_intro,
    deduped::decision_date AS decision_date, deduped::history_date AS history_date,
    deduped::history_index AS history_index, deduped::sp500 AS sp500, deduped::vix AS vix,
    deduped::fed_funds AS fed_funds, deduped::return_1d AS return_1d, deduped::return_5d AS return_5d,
    deduped::return_20d AS return_20d, deduped::vol_5d AS vol_5d, deduped::vol_20d AS vol_20d,
    deduped::vix_change_5d AS vix_change_5d, deduped::target_date AS target_date,
    deduped::target_close AS target_close, deduped::target_return AS target_return,
    deduped::target_vix AS target_vix, deduped::target_direction AS target_direction,
    deduped::source AS source, deduped::source_url AS source_url,
    deduped::asset_code AS asset_code, deduped::asset_label AS asset_label,
    deduped::ust10y AS ust10y, deduped::curve_2s10s AS curve_2s10s, deduped::wti AS wti,
    deduped::cpi_yoy AS cpi_yoy, deduped::unemployment AS unemployment,
    bounds::win_low AS win_low, bounds::win_high AS win_high,
    (bounds::win_high > bounds::win_low
        ? (deduped::sp500 - bounds::win_low) / (bounds::win_high - bounds::win_low)
        : 0.5) AS range_pos,
    (deduped::vol_20d IS NULL ? (double)null : deduped::vol_20d / SQRT(252.0)) AS daily_sigma,
    ((deduped::vol_20d IS NULL OR deduped::vol_20d == 0.0 OR deduped::return_1d IS NULL)
        ? (double)null
        : deduped::return_1d / (deduped::vol_20d / SQRT(252.0))) AS move_z;

STORE features INTO '$OUTPUT' USING PigStorage(',');
