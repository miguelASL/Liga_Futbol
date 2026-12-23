select
    season,
    count(*) as team_count
from {{ ref('mart_league_table') }}
group by season
having count(*) != 20
