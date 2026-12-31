-- M4 KPI query (design 7.2): one row per run record of the study, from the sumo_sim tables (Trino SQL).
-- Every table reference has its own study_id filter with one positional parameter (R6.8). The state machine
-- binds the quoted study id to each parameter; the workflow stack counts them, so this file holds no other
-- parameter marker, not even in a comment. Units: seconds and metres, as the column names say.
SELECT
  r.variant_id,
  r.quality_gate.valid AS valid,
  t.background_delay_s,
  coalesce(t.background_unfinished, 0) AS background_unfinished,
  t.delivery_trips,
  coalesce(t.delivery_unfinished, 0) AS delivery_unfinished,
  t.delivery_median_duration_s,
  t.delivery_p90_duration_s,
  t.delivery_waiting_s,
  g.max_gate_queue_m,
  s.teleports,
  s.vehicles_inserted,
  s.vehicles_waiting,
  coalesce(t.n, 0) AS rows_tripinfo,
  coalesce(e.n, 0) AS rows_edgedata,
  coalesce(g.n, 0) AS rows_gate_queue,
  coalesce(s.n, 0) AS rows_stats,
  coalesce(c.n, 0) AS rows_conflicts
FROM runs r
LEFT JOIN (
  SELECT
    variant_id,
    count(*) AS n,
    -- background: every row that is not a delivery (vtype may be null: it counts as background)
    sum(CASE WHEN coalesce(vtype, '') NOT LIKE 'delivery.%' THEN time_loss + coalesce(depart_delay, 0) END)
      AS background_delay_s,
    count_if(coalesce(vtype, '') NOT LIKE 'delivery.%' AND NOT finished) AS background_unfinished,
    -- deliveries: vtype delivery.<fleet> (P4). delivery_trips and the three delivery KPIs are null for a run with
    -- no delivery row, as every baseline run is. delivery_unfinished counts the delivery rows of lorries still
    -- driving at the end of the run (design 5.2, the delivery statistics): 0 for a run with no such row
    nullif(count_if(vtype LIKE 'delivery.%'), 0) AS delivery_trips,
    count_if(vtype LIKE 'delivery.%' AND NOT finished) AS delivery_unfinished,
    approx_percentile(CASE WHEN vtype LIKE 'delivery.%' THEN duration END, 0.5) AS delivery_median_duration_s,
    approx_percentile(CASE WHEN vtype LIKE 'delivery.%' THEN duration END, 0.9) AS delivery_p90_duration_s,
    approx_percentile(CASE WHEN vtype LIKE 'delivery.%' THEN waiting_time END, 0.5) AS delivery_waiting_s
  FROM tripinfo
  WHERE study_id = ?
  GROUP BY variant_id
) t ON t.variant_id = r.variant_id
LEFT JOIN (
  SELECT variant_id, count(*) AS n
  FROM edgedata
  WHERE study_id = ?
  GROUP BY variant_id
) e ON e.variant_id = r.variant_id
LEFT JOIN (
  SELECT variant_id, count(*) AS n, max(max_jam_length_in_meters) AS max_gate_queue_m
  FROM gate_queue
  WHERE study_id = ?
  GROUP BY variant_id
) g ON g.variant_id = r.variant_id
LEFT JOIN (
  SELECT
    variant_id,
    count(*) AS n,
    max(teleports_total) AS teleports,
    max(vehicles_inserted) AS vehicles_inserted,
    max(vehicles_waiting) AS vehicles_waiting
  FROM stats
  WHERE study_id = ?
  GROUP BY variant_id
) s ON s.variant_id = r.variant_id
LEFT JOIN (
  SELECT variant_id, count(*) AS n
  FROM conflicts
  WHERE study_id = ?
  GROUP BY variant_id
) c ON c.variant_id = r.variant_id
WHERE r.study_id = ?
ORDER BY r.variant_id
