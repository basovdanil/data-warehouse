select id as sku, name as product_name, category from {{ source('raw','products') }}
