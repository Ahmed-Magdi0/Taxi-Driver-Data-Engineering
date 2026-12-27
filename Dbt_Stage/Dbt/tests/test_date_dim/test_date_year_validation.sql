select *
from {{ ref('date_dim') }}
where year not between 2009 and year(current_date)
