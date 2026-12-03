-- BigQuery source for the shared funnel query. Run the assembled SQL in the US location.
WITH raw_ga4 AS (
    SELECT
        user_pseudo_id,
        (SELECT MAX(p.value.int_value) FROM UNNEST(event_params) AS p
         WHERE p.key = 'ga_session_id') AS ga_session_id,
        COALESCE(NULLIF(device.category, ''), 'unknown') AS device,
        event_name,
        event_timestamp AS event_micros
    FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
    WHERE _TABLE_SUFFIX BETWEEN '20201231' AND '20210131'
      AND event_name IN ('view_item', 'add_to_cart', 'begin_checkout', 'purchase')
),
events AS (
    SELECT CONCAT(user_pseudo_id, ':', CAST(ga_session_id AS STRING)) AS session_id,
           device, event_name, event_micros,
           CASE WHEN event_micros >= UNIX_MICROS(TIMESTAMP '2021-01-01 00:00:00+00')
                  AND event_micros < UNIX_MICROS(TIMESTAMP '2021-01-31 00:00:00+00')
                THEN 1 ELSE 0 END AS entry_eligible
    FROM raw_ga4
    WHERE user_pseudo_id IS NOT NULL AND ga_session_id IS NOT NULL
)
