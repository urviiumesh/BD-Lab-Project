raw = LOAD '$INPUT' USING PigStorage(',') AS (
    event_id:chararray, symbol:chararray, event_time:chararray,
    open:double, high:double, low:double, close:double, volume:double,
    source:chararray, data_label:chararray
);
valid = FILTER raw BY event_id IS NOT NULL AND symbol IS NOT NULL AND close IS NOT NULL AND close > 0 AND volume >= 0;
deduped = DISTINCT valid;
normalized = FOREACH deduped GENERATE event_id, symbol, event_time, open, high, low, close, volume, source, data_label;
grouped = GROUP normalized BY symbol;
summary = FOREACH grouped GENERATE group AS symbol,
    COUNT(normalized) AS observations,
    MIN(normalized.close) AS min_close,
    MAX(normalized.close) AS max_close,
    AVG(normalized.close) AS average_close,
    SUM(normalized.volume) AS total_volume;
ordered = ORDER summary BY symbol;
STORE normalized INTO '$OUTPUT/records' USING PigStorage(',');
STORE ordered INTO '$OUTPUT/summary' USING PigStorage(',');
