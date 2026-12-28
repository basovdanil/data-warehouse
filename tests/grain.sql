select month_start,store_name as label from {{ ref('mart_store_month') }}
group by 1,2 having count(*)<>1
union all
select month_start,category from {{ ref('mart_category_month') }}
group by 1,2 having count(*)<>1
