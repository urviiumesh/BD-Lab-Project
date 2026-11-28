raw = LOAD '$INPUT' USING PigStorage(',') AS (
    event_id:chararray, event_date:chararray, country:chararray,
    category:chararray, mentions:int, tone:double, source:chararray,
    data_label:chararray
);
valid = FILTER raw BY event_id IS NOT NULL AND event_date IS NOT NULL AND country IS NOT NULL AND mentions >= 0;
deduped = DISTINCT valid;
grouped = GROUP deduped BY (event_date, country, category);
summary = FOREACH grouped GENERATE
    FLATTEN(group) AS (event_date, country, category),
    COUNT(deduped) AS event_count,
    SUM(deduped.mentions) AS total_mentions,
    AVG(deduped.tone) AS average_tone;
ordered = ORDER summary BY event_date, country, category;
STORE ordered INTO '$OUTPUT' USING PigStorage(',');
