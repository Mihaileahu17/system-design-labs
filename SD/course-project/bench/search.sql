-- pgbench script: one search (FR-7) on the real schema, with random category, sector, day, start hour and duration.
-- Times are Chișinău local; the database timezone is Europe/Chisinau (run.sh).
\set cat random(1, 3)
\set sec random(1, 5)
\set dayoff random(1, 30)
\set hour random(8, 18)
\set dur random(1, 4)
SELECT p.provider_id, p.display_name, p.rating_sum, p.rating_count, p.sessions_done
FROM provider_profile p
WHERE p.categories @> ARRAY[(ARRAY['babysitter', 'tutor', 'elder_carer'])[:cat]]
  AND p.sectors @> ARRAY[(ARRAY['botanica', 'buiucani', 'centru', 'ciocana', 'riscani'])[:sec]]
  AND p.verification_state = 'approved' AND NOT p.suspended
  AND p.verified_until >= current_date + :dayoff
  AND EXISTS (
      SELECT 1 FROM weekly_slot w
      WHERE w.provider_id = p.provider_id
        AND w.weekday = extract(isodow FROM current_date + :dayoff)
        AND w.starts <= make_time(:hour, 0, 0)
        AND w.ends >= make_time(:hour, 0, 0) + make_interval(hours => :dur))
  AND NOT EXISTS (
      SELECT 1 FROM blocked_day b
      WHERE b.provider_id = p.provider_id AND b.day = current_date + :dayoff)
  AND NOT EXISTS (
      SELECT 1 FROM session s
      WHERE s.provider_id = p.provider_id AND s.state = 'scheduled'
        AND s.during && tstzrange((current_date + :dayoff) + make_time(:hour, 0, 0),
                                  (current_date + :dayoff) + make_time(:hour, 0, 0) + make_interval(hours => :dur)))
ORDER BY p.rating_sum::numeric / nullif(p.rating_count, 0) DESC NULLS LAST, p.sessions_done DESC, p.provider_id
LIMIT 20;
