select id as line_id, receipt as receipt_id, sold_on, store_id, sku,
       qty, price, cost, revision
from {{ source('raw','lines') }}
