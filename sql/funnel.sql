-- The events source supplies session_id, device, event_name, event_micros and entry_eligible.
WITH distinct_events AS (
    SELECT DISTINCT session_id, device, event_name, event_micros, entry_eligible
    FROM events
),
views AS (
    SELECT session_id, MIN(event_micros) AS view_at
    FROM distinct_events
    WHERE event_name = 'view_item' AND entry_eligible = 1
    GROUP BY session_id
),
cohort AS (
    SELECT v.session_id, v.view_at, MIN(e.device) AS device
    FROM views AS v
    JOIN distinct_events AS e
      ON e.session_id = v.session_id AND e.event_micros = v.view_at
     AND e.event_name = 'view_item' AND e.entry_eligible = 1
    GROUP BY v.session_id, v.view_at
),
carts AS (
    SELECT c.session_id, c.device, c.view_at, MIN(e.event_micros) AS cart_at
    FROM cohort AS c
    LEFT JOIN distinct_events AS e
      ON e.session_id = c.session_id AND e.event_name = 'add_to_cart'
     AND e.event_micros > c.view_at AND e.event_micros <= c.view_at + 1800000000
    GROUP BY c.session_id, c.device, c.view_at
),
checkouts AS (
    SELECT c.session_id, c.device, c.view_at, c.cart_at,
           MIN(e.event_micros) AS checkout_at
    FROM carts AS c
    LEFT JOIN distinct_events AS e
      ON e.session_id = c.session_id AND e.event_name = 'begin_checkout'
     AND e.event_micros > c.cart_at AND e.event_micros <= c.view_at + 1800000000
    GROUP BY c.session_id, c.device, c.view_at, c.cart_at
),
purchases AS (
    SELECT c.session_id, c.device, c.view_at, c.cart_at, c.checkout_at,
           MIN(e.event_micros) AS purchase_at
    FROM checkouts AS c
    LEFT JOIN distinct_events AS e
      ON e.session_id = c.session_id AND e.event_name = 'purchase'
     AND e.event_micros > c.checkout_at AND e.event_micros <= c.view_at + 1800000000
    GROUP BY c.session_id, c.device, c.view_at, c.cart_at, c.checkout_at
),
summary AS (
    SELECT device AS segment, COUNT(*) AS views, COUNT(cart_at) AS carts,
           COUNT(checkout_at) AS checkouts, COUNT(purchase_at) AS purchases
    FROM purchases
    GROUP BY device
    UNION ALL
    SELECT 'all' AS segment, COUNT(*), COUNT(cart_at), COUNT(checkout_at),
           COUNT(purchase_at)
    FROM purchases
)
SELECT segment, views, carts, checkouts, purchases,
       ROUND(100.0 * carts / NULLIF(views, 0), 2) AS view_to_cart_pct,
       ROUND(100.0 * checkouts / NULLIF(carts, 0), 2) AS cart_to_checkout_pct,
       ROUND(100.0 * purchases / NULLIF(checkouts, 0), 2) AS checkout_to_purchase_pct,
       ROUND(100.0 * purchases / NULLIF(views, 0), 2) AS end_to_end_pct
FROM summary
ORDER BY CASE WHEN segment = 'all' THEN 0 ELSE 1 END, segment;
