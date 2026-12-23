select
    season,
    player_name,
    count(*) as row_count
from {{ ref('stg_squad') }}
group by season, player_name
having count(*) > 1
