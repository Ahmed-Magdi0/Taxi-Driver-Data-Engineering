{{ config(materialized='table') }}
with base as (
    select distinct payment_type
    from {{ ref('clean_trips') }}
)

select 
    row_number() over(order by payment_type) as payment_type_sk,
      payment_type ,
    case 
        when payment_type = 0 then 'Flex Fare trip'
        when payment_type = 1 then 'Credit card'
        when payment_type = 2 then 'Cash'
        when payment_type = 3 then 'No charge'
        when payment_type = 4 then 'Dispute'
        when payment_type = 5 then 'Unknown'
        else 'Voided trip'
    end as payment_type_name
from base
