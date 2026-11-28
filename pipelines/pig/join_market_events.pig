market_raw = LOAD '$MARKET_INPUT' USING PigStorage(',') AS (
    event_id:chararray, symbol:chararray, event_time:chararray,
    open:double, high:double, low:double, close:double, volume:double,
    source:chararray, data_label:chararray
);
events_raw = LOAD '$EVENT_INPUT' USING PigStorage(',') AS (
    event_id:chararray, event_date:chararray, country:chararray,
    category:chararray, mentions:int, tone:double, source:chararray,
    data_label:chararray
);
market_valid = FILTER market_raw BY close IS NOT NULL AND close > 0;
events_valid = FILTER events_raw BY event_date IS NOT NULL AND mentions >= 0;
market_day = FOREACH market_valid GENERATE SUBSTRING(event_time,0,10) AS event_date, symbol, event_time, close, volume;
market_unique = DISTINCT market_day;
events_unique = DISTINCT events_valid;
joined = JOIN market_unique BY event_date, events_unique BY event_date;
selected = FOREACH joined GENERATE market_unique::event_date AS event_date,
    market_unique::symbol AS symbol, market_unique::close AS close,
    events_unique::country AS country, events_unique::category AS category,
    events_unique::mentions AS mentions, events_unique::tone AS tone;
STORE selected INTO '$OUTPUT' USING PigStorage(',');
