select d.month_start, s.store_name, count(distinct f.receipt_id) as receipts,
       sum(f.qty) as units, sum(f.revenue) as revenue, sum(f.cogs) as cogs,
       sum(f.gross_profit) as gross_profit,
       round(sum(f.revenue)::numeric/count(distinct f.receipt_id),2) as avg_ticket,
       round(100.0*sum(f.gross_profit)/nullif(sum(f.revenue),0),2) as margin_pct
from {{ ref('fct_sales') }} f
join {{ ref('dim_store') }} s using(store_id)
join {{ ref('dim_date') }} d using(sold_on)
group by d.month_start,s.store_name
