select d::date as sold_on, date_trunc('month', d)::date as month_start,
       extract(isodow from d)::int as weekday
from generate_series(date '2025-01-01', date '2025-12-31', interval '1 day') as t(d)
