select d.month_start, p.category, sum(f.qty) as units,
       sum(f.revenue) as revenue, sum(f.gross_profit) as gross_profit,
       round(100.0*sum(f.revenue)/nullif(sum(sum(f.revenue)) over(partition by d.month_start),0),2)
       as revenue_share_pct
from {{ ref('fct_sales') }} f
join {{ ref('dim_product') }} p using(sku)
join {{ ref('dim_date') }} d using(sold_on)
group by d.month_start,p.category
