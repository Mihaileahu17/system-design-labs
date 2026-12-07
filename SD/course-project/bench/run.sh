#!/bin/sh
# Measures the search query (section 4.4) and simultaneous acceptances (6.2.7) on the schema of api/app/db/models.py. Needs Docker and uv. Usage: sh run.sh
set -e
cd "$(dirname "$0")"
C=cp-search-bench
export DATABASE_URL=postgresql+psycopg://postgres:bench@127.0.0.1:54329/sprijin
docker run -d --name $C --cpus=1 --memory=1g -p 127.0.0.1:54329:5432 -e POSTGRES_PASSWORD=bench -e POSTGRES_DB=sprijin postgres:17-alpine >/dev/null 2>&1 || true
until docker exec $C pg_isready -U postgres -q 2>/dev/null; do sleep 1; done
sleep 2
docker exec $C psql -U postgres -d sprijin -qc "ALTER DATABASE sprijin SET timezone TO 'Europe/Chisinau'"
(cd ../api && uv run alembic upgrade head && PYTHONPATH=. uv run --group bench python ../bench/seed.py)
docker cp search.sql $C:/search.sql
docker exec $C psql -U postgres -d sprijin -c "SELECT (SELECT count(*) FROM provider_profile) providers, (SELECT count(*) FROM weekly_slot) slots, (SELECT count(*) FROM session) sessions, (SELECT count(*) FROM session WHERE state='scheduled') future_scheduled, pg_size_pretty(pg_database_size('sprijin')) db_size;"
echo "--- 1) target rate: 10 searches/s for 60 s"
docker exec $C sh -c 'rm -f /tmp/pgbench_log*; cd /tmp && pgbench -U postgres -n -f /search.sql -c 4 -j 2 -R 10 -T 60 -l sprijin | grep -E "latency|tps|processed"'
docker exec $C sh -c 'cat /tmp/pgbench_log.*' | awk '{print $3/1000}' | sort -n | awk '{a[NR]=$1} END {printf "searches=%d  p50=%.2f ms  p95=%.2f ms  p99=%.2f ms  max=%.2f ms\n", NR, a[int(NR*0.50)], a[int(NR*0.95)], a[int(NR*0.99)], a[NR]}'
echo "--- 2) capacity: as fast as possible, 4 clients, 30 s"
docker exec $C sh -c 'rm -f /tmp/pgbench_log*; cd /tmp && pgbench -U postgres -n -f /search.sql -c 4 -j 2 -T 30 -l sprijin | grep -E "latency|tps|processed"'
docker exec $C sh -c 'cat /tmp/pgbench_log.*' | awk '{print $3/1000}' | sort -n | awk '{a[NR]=$1} END {printf "searches=%d  p50=%.2f ms  p95=%.2f ms  p99=%.2f ms  max=%.2f ms\n", NR, a[int(NR*0.50)], a[int(NR*0.95)], a[int(NR*0.99)], a[NR]}'
echo "--- 3) one typical search: tutor, centru, in 5 days, 16:00, 2 hours"
docker exec $C psql -U postgres -d sprijin -c "$(sed -n '/^SELECT/,$p' search.sql | sed 's/:cat/2/; s/:sec/3/; s/:dayoff/5/g; s/:hour/16/g; s/:dur/2/g' | sed 's/^SELECT/EXPLAIN (ANALYZE, BUFFERS) SELECT/')" | grep -E "Planning Time|Execution Time|Buffers: shared" | tail -3
docker exec $C psql -U postgres -d sprijin -tc "SELECT count(*) FROM ($(sed -n '/^SELECT/,$p' search.sql | sed 's/:cat/2/; s/:sec/3/; s/:dayoff/5/g; s/:hour/16/g; s/:dur/2/g; s/LIMIT 20;//')) t" | xargs echo "matching providers:"
echo "--- 4) simultaneous acceptances (section 6.2.7), ~5 min"
(cd ../api && PYTHONPATH=. uv run python ../bench/accept_race.py)

docker rm -f $C >/dev/null
