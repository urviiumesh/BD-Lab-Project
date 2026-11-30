raw = LOAD '$INPUT' USING PigStorage(',') AS (
    case_id:chararray, case_title:chararray, case_intro:chararray,
    decision_date:chararray, history_date:chararray, history_index:int,
    sp500:double, vix:double, fed_funds:double, return_1d:double,
    return_5d:double, return_20d:double, vol_5d:double, vol_20d:double,
    vix_change_5d:double, target_date:chararray, target_close:double,
    target_return:double, target_vix:double, target_direction:chararray,
    source:chararray, source_url:chararray
);
valid = FILTER raw BY case_id IS NOT NULL AND history_date IS NOT NULL AND sp500 IS NOT NULL;
deduped = DISTINCT valid;
features = FOREACH deduped GENERATE case_id, case_title, case_intro,
    decision_date, history_date, history_index, sp500, vix, fed_funds,
    return_1d, return_5d, return_20d, vol_5d, vol_20d, vix_change_5d,
    target_date, target_close, target_return, target_vix, target_direction,
    source, source_url;
STORE features INTO '$OUTPUT' USING PigStorage(',');
