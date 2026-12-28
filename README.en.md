# Retail Data Warehouse

[Store mart](samples/mart_store_month.csv) · [Category mart](samples/mart_category_month.csv) · [Русский](README.md)

A reproducible PostgreSQL 16 warehouse for four fictional stores and nine products in 2025. All data is synthetic. Python loads 65,564 lines from 26,211 receipts. dbt builds a sales fact, three dimensions and monthly marts. Final revenue is RUB 24,309,985 and gross profit is RUB 9,299,607.

## Run with Docker Compose v2

```sh
docker compose build pipeline
docker compose run --rm pipeline
docker compose run --rm pipeline
docker compose exec db psql -U warehouse -d retail -c "select * from analytics.mart_store_month order by 1,2 limit 8"
docker compose down
```

The database has no published host port. Use the dedicated demo database only. Set DW_PASSWORD before first startup to override the local example password. The named volume survives shutdown.

## Engineering decisions

- Each receipt line has a stable key and increasing revision. Transactional upserts reject stale versions. A January correction increases revenue by RUB 380 without adding rows.
- The incremental fact compares source revisions with existing keys, so late corrections survive. This scans the source. Dimensions and marts are rebuilt. Hard deletes and historical versions are outside scope.
- Monthly store metrics use distinct receipts. Category sales shares use a monthly window denominator. Aggregate margin is total gross profit divided by revenue.
- CI runs two complete passes on one volume. Each pass builds seven models twice and runs 24 dbt tests per build. Python also compares both marts to the CSV snapshots and recalculates totals independently.

[Half-year analysis](analyses/review.sql) shows North store gross margin falling from 38.93% to 33.47% despite growing revenue. The generator adds RUB 10 to unit cost there from July onward.
