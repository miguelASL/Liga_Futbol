select
    season,
    cast(shirt_number as varchar) as duplicate_key,
    count(*) as row_count
from {{ ref('stg_squad') }}
group by season, shirt_number
having count(*) > 1
