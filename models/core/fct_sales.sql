{{ config(materialized='incremental', unique_key='line_id', incremental_strategy='delete+insert',
          indexes=[{'columns':['line_id'], 'unique': true}]) }}

select s.line_id, s.receipt_id, s.sold_on, s.store_id, s.sku, s.qty,
       s.qty*s.price as revenue, s.qty*s.cost as cogs,
       s.qty*(s.price-s.cost) as gross_profit, s.revision
from {{ ref('stg_lines') }} s
{% if is_incremental() %}
left join {{ this }} f on f.line_id=s.line_id
where f.line_id is null or s.revision>f.revision
{% endif %}
