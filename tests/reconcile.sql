with expected as (
    select date_trunc('month', sold_on)::date as month_start,
           sum(qty*price) as revenue, sum(qty*(price-cost)) as profit
    from {{ source('raw','lines') }} group by 1
), marts as (
    select 'stores' as kind, month_start, sum(revenue) as revenue, sum(gross_profit) as profit
    from {{ ref('mart_store_month') }} group by 2
    union all
    select 'categories', month_start, sum(revenue), sum(gross_profit)
    from {{ ref('mart_category_month') }} group by 2
)
select m.kind, m.month_start, e.month_start as expected_month
from (select * from expected cross join (values ('stores'),('categories')) v(kind)) e
full join marts m using(month_start,kind)
where m.revenue is distinct from e.revenue or m.profit is distinct from e.profit
