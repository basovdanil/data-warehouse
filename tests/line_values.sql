select f.line_id, r.id from {{ ref('fct_sales') }} f
full join {{ source('raw','lines') }} r on r.id=f.line_id
where (f.receipt_id,f.sold_on,f.store_id,f.sku,f.qty,f.revenue,f.cogs,f.gross_profit,f.revision)
is distinct from (r.receipt,r.sold_on,r.store_id,r.sku,r.qty,r.price*r.qty,r.cost*r.qty,
                  (r.price-r.cost)*r.qty,r.revision)
