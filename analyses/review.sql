-- Compare gross margin across halves, weighting by revenue.
with halves as (
    select store_name,
           case when month_start < date '2025-07-01' then 1 else 2 end as half,
           sum(revenue) as revenue, sum(gross_profit) as profit
    from analytics.mart_store_month group by 1,2
)
select store_name, half, revenue, profit, round(100.0*profit/revenue,2) as margin_pct
from halves order by 1,2;
